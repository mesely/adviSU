import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import App from "./App";
import { currentSprint, type Board, type Sprint } from "@/lib/board";
import { renderApp } from "./render";

const fields = { description: "", done_when: "", epic: "E1", points: 2, depends_on: [] as string[] };
const BOARD: Board = {
  sprints: [
    { id: "S1", name: "Sprint 1", goal: "Veri seti", release: "v1.0.2", start: "2026-12-25", end: "2027-01-01" },
    { id: "S2", name: "Sprint 2", goal: "Eğitim", release: "", start: "2027-01-01", end: "2027-01-08" },
  ],
  tasks: [
    { ...fields, id: "D-01", title: "Öğretmen modeli seç", type: "decision", status: "todo", owners: ["selman"], sprint: "S1" },
    { ...fields, id: "C-101", title: "Soru havuzu", type: "iteration", status: "todo", owners: ["claude"], sprint: "S1", depends_on: ["D-01"] },
    { ...fields, id: "K-206", title: "Bellek kontrolü", type: "run", status: "review", owners: ["korhan"], sprint: "S2" },
  ],
};

let calls: Array<{ method: string; path: string; body: Record<string, unknown> | undefined }>;
let refuse: string | null;

beforeEach(() => {
  calls = [];
  refuse = null;
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init: RequestInit = {}) => {
      const path = new URL(url).pathname;
      const method = init.method ?? "GET";
      const body = init.body ? JSON.parse(String(init.body)) : undefined;
      if (!path.startsWith("/scrum")) return Response.json({});
      if (method === "GET") return Response.json(structuredClone(BOARD));
      calls.push({ method, path, body });
      if (refuse) return Response.json({ detail: refuse }, { status: 422 });
      if (method === "DELETE") return new Response(null, { status: 204 });
      const id = path.split("/")[3];
      const existing = [...BOARD.tasks, ...BOARD.sprints].find((row) => row.id === id);
      return Response.json({ ...existing, id: id ?? "T-1", ...body }, { status: id ? 200 : 201 });
    }),
  );
});
afterEach(() => vi.unstubAllGlobals());

const openBoard = async (view: string) => {
  renderApp(<App />, { role: "admin", route: `/scrum?view=${view}` });
  await screen.findAllByText(view === "stack" ? "Mimari" : /Sprint 1/);
};
const column = (name: string) => screen.getByRole("region", { name });

describe("access", () => {
  it("sends students back to the chat and never asks the server for the board", async () => {
    renderApp(<App />, { role: "student", route: "/scrum" });
    await waitFor(() => expect(screen.queryByRole("heading", { name: "Proje panosu" })).toBeNull());
    expect(vi.mocked(fetch).mock.calls.some(([url]) => String(url).includes("/scrum"))).toBe(false);
  });

  it("opens the backlog from its short address", async () => {
    renderApp(<App />, { role: "admin", route: "/backlog" });
    expect(await screen.findByRole("button", { name: "Backlog" })).toHaveAttribute("aria-current", "page");
  });
});

describe("sprint board", () => {
  it("shows the current sprint's tasks by status, and what each one waits for", async () => {
    vi.setSystemTime(new Date("2026-12-28T10:00:00"));
    await openBoard("board");
    vi.useRealTimers();
    expect(within(column("Yapılacak")).getByText("Soru havuzu")).toBeInTheDocument();
    expect(within(column("Yapılacak")).getByText("D-01 bekleniyor")).toBeInTheDocument();
    expect(screen.queryByText("Bellek kontrolü")).toBeNull();
    fireEvent.change(screen.getByLabelText("Sprint"), { target: { value: "S2" } });
    expect(within(column("İncelemede")).getByText("Bellek kontrolü")).toBeInTheDocument();
  });

  it("moves a task with drag and drop and with the status menu", async () => {
    await openBoard("board");
    fireEvent.change(screen.getByLabelText("Sprint"), { target: { value: "S1" } });
    fireEvent.drop(column("Devam ediyor"), { dataTransfer: { getData: () => "C-101" } });
    await waitFor(() => expect(within(column("Devam ediyor")).getByText("Soru havuzu")).toBeInTheDocument());
    expect(calls).toEqual([{ method: "PATCH", path: "/scrum/tasks/C-101", body: { status: "in_progress" } }]);
    fireEvent.change(screen.getByLabelText("C-101 durumu"), { target: { value: "done" } });
    await waitFor(() => expect(within(column("Bitti")).getByText("Soru havuzu")).toBeInTheDocument());
  });

  it("puts a refused move back", async () => {
    await openBoard("board");
    fireEvent.change(screen.getByLabelText("Sprint"), { target: { value: "S1" } });
    refuse = "unknown_sprint";
    fireEvent.change(screen.getByLabelText("C-101 durumu"), { target: { value: "done" } });
    await waitFor(() => expect(calls).toHaveLength(1));
    await waitFor(() => expect(within(column("Yapılacak")).getByText("Soru havuzu")).toBeInTheDocument());
  });
});

describe("backlog", () => {
  it("assigns people with one click and keeps decisions away from Claude Code", async () => {
    await openBoard("backlog");
    fireEvent.click(within(screen.getByRole("group", { name: "C-101 kime atandı" })).getByRole("button", { name: "Korhan" }));
    await waitFor(() => expect(calls[0]).toEqual({ method: "PATCH", path: "/scrum/tasks/C-101", body: { owners: ["claude", "korhan"] } }));
    expect(within(screen.getByRole("group", { name: "D-01 kime atandı" })).getByRole("button", { name: "Claude Code" })).toBeDisabled();
  });

  it("moves a task to another sprint and filters by person", async () => {
    await openBoard("backlog");
    fireEvent.change(screen.getByLabelText("C-101 sprinti"), { target: { value: "" } });
    await waitFor(() => expect(calls[0].body).toEqual({ sprint: null }));
    fireEvent.click(within(screen.getByRole("group", { name: "Kişiye göre süz" })).getByRole("button", { name: "Korhan" }));
    expect(screen.getByText("Bellek kontrolü")).toBeInTheDocument();
    expect(screen.queryByText("Soru havuzu")).toBeNull();
  });
});

describe("task form", () => {
  it("creates a task with its owner, and an edit sends only the changed field", async () => {
    await openBoard("backlog");
    fireEvent.click(screen.getAllByRole("button", { name: "Yeni görev" })[0]);
    let dialog = screen.getByRole("dialog");
    fireEvent.change(within(dialog).getByLabelText("Görev"), { target: { value: "Yeni iş" } });
    fireEvent.click(within(dialog).getByRole("button", { name: "Selman" }));
    fireEvent.click(within(dialog).getByRole("button", { name: "Görevi ekle" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(calls[0]).toMatchObject({ method: "POST", path: "/scrum/tasks", body: { title: "Yeni iş", owners: ["selman"], sprint: "S1" } });
    expect(screen.getByText("Yeni iş")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Soru havuzu/ }));
    dialog = screen.getByRole("dialog");
    fireEvent.change(within(dialog).getByLabelText("Puan (1 ≈ yarım gün)"), { target: { value: "5" } });
    fireEvent.click(within(dialog).getByRole("button", { name: "Kaydet" }));
    await waitFor(() => expect(calls[1]).toEqual({ method: "PATCH", path: "/scrum/tasks/C-101", body: { points: 5 } }));
  });

  it("keeps the form open with what was typed when the server refuses it", async () => {
    await openBoard("backlog");
    refuse = "invalid_field";
    fireEvent.click(screen.getAllByRole("button", { name: "Yeni görev" })[0]);
    fireEvent.change(screen.getByLabelText("Görev"), { target: { value: "Kaybolmasın" } });
    fireEvent.click(screen.getByRole("button", { name: "Görevi ekle" }));
    await waitFor(() => expect(calls).toHaveLength(1));
    await waitFor(() => expect(screen.getByLabelText("Görev")).toHaveValue("Kaybolmasın"));
  });

  it("asks before deleting", async () => {
    await openBoard("backlog");
    fireEvent.click(screen.getByRole("button", { name: /Soru havuzu/ }));
    fireEvent.click(screen.getByRole("button", { name: "Sil" }));
    expect(calls).toHaveLength(0);
    fireEvent.click(within(screen.getByRole("alertdialog")).getByRole("button", { name: "Sil" }));
    await waitFor(() => expect(calls[0]).toMatchObject({ method: "DELETE", path: "/scrum/tasks/C-101" }));
    await waitFor(() => expect(screen.queryByText("Soru havuzu")).toBeNull());
  });
});

describe("sprints", () => {
  it("edits dates, and refuses an end before the start", async () => {
    await openBoard("sprints");
    const form = screen.getByRole("form", { name: "Sprint 1" });
    fireEvent.change(within(form).getByLabelText("Bitiş"), { target: { value: "2026-12-01" } });
    expect(within(form).getByRole("alert")).toHaveTextContent("Bitiş tarihi başlangıçtan önce olamaz.");
    expect(within(form).getByRole("button", { name: "Kaydet" })).toBeDisabled();
    fireEvent.change(within(form).getByLabelText("Bitiş"), { target: { value: "2027-01-04" } });
    fireEvent.click(within(form).getByRole("button", { name: "Kaydet" }));
    await waitFor(() => expect(calls[0]).toMatchObject({ method: "PATCH", path: "/scrum/sprints/S1", body: { end: "2027-01-04" } }));
  });

  it("picks the running sprint, the new one on a changeover day, and the next one in between", () => {
    const sprints = BOARD.sprints as Sprint[];
    expect(currentSprint(sprints, "2026-12-22")?.id).toBe("S1");
    expect(currentSprint(sprints, "2026-12-30")?.id).toBe("S1");
    expect(currentSprint(sprints, "2027-01-01")?.id).toBe("S2");
    expect(currentSprint(sprints, "2027-03-01")?.id).toBe("S2");
    expect(currentSprint([], "2027-03-01")).toBeUndefined();
  });
});

describe("architecture and technologies", () => {
  it("lists languages, technologies and methods with a place to learn each", async () => {
    await openBoard("stack");
    for (const name of ["Python 3.12", "TypeScript", "Dart", "Next.js (App Router)", "FastAPI + Uvicorn", "QLoRA"]) {
      expect(screen.getByText(name)).toBeInTheDocument();
    }
    expect(screen.getByRole("link", { name: "RAFT hakkında öğren" })).toHaveAttribute("href", "https://arxiv.org/abs/2403.10131");
  });
});
