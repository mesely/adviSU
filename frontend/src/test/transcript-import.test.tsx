import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { useState } from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import TranscriptImportProvider, { TranscriptCancelled, useTranscriptImport } from "@/contexts/TranscriptImportContext";
import { withoutPersonalNumbers } from "@/lib/transcript-picture";
import { renderApp } from "./render";

const picture = vi.hoisted(() => ({ hasReadableText: vi.fn(), readPictures: vi.fn(), releasePictures: vi.fn() }));
vi.mock("@/lib/transcript-picture", async (original) => ({ ...(await original<object>()), ...picture }));

const line = (text: string, y: number) => ({ text, box: { x0: 10, y0: y, x1: 900, y1: y + 20 } });
const course = (code: string, grade: string, checks: string[], first_line: number) => ({
  code, title: code, grade, term: "Fall 2023-2024", su_credits: 3, checks, page: 0, first_line, last_line: first_line,
});
const draft = {
  courses: [course("CS 201", "A", ["grade"], 0), course("MATH 101", "B", [], 1)],
  gpa: 3.5, reported_gpa: 3.35, program: "CS", first_term: "202301",
};
const imported = { matched_course_codes: ["CS 201", "MATH 101"], unmatched_course_codes: [] };
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });

function Screen() {
  const importTranscript = useTranscriptImport();
  const [result, setResult] = useState("");
  return (
    <>
      <button
        onClick={() =>
          importTranscript("student", new File(["%PDF-"], "t.pdf")).then(
            (value) => setResult(`saved ${value.matched_course_codes.length}`),
            (error) => setResult(error instanceof TranscriptCancelled ? "cancelled" : `failed: ${error.message}`),
          )
        }
      >
        import
      </button>
      <output>{result}</output>
    </>
  );
}

describe("transcript import", () => {
  let calls: { url: string; body: unknown }[];

  function serve(answers: Record<string, () => Response>) {
    calls = [];
    vi.stubGlobal("fetch", vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input).replace(/^.*\/users\/student/, "");
      calls.push({ url, body: typeof init?.body === "string" ? JSON.parse(init.body) : null });
      return (answers[url] ?? (() => json({})))();
    }));
  }
  const start = () => {
    renderApp(<TranscriptImportProvider><Screen /></TranscriptImportProvider>, { role: "student" });
    fireEvent.click(screen.getByText("import"));
  };

  beforeEach(() => {
    picture.readPictures.mockResolvedValue([{ image: "blob:page", width: 1000, height: 1400, lines: [line("CS 201 A", 100), line("MATH 101 B", 140)] }]);
  });
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.clearAllMocks();
  });

  it("sends a PDF with text straight to the server", async () => {
    picture.hasReadableText.mockResolvedValue(true);
    serve({ "/transcript": () => json(imported) });
    start();
    expect(await screen.findByText("saved 2")).toBeInTheDocument();
    expect(calls.map((call) => call.url)).toEqual(["/transcript"]);
  });

  it("shows what was read from a picture and saves only the confirmed grades", async () => {
    picture.hasReadableText.mockResolvedValue(false);
    serve({ "/transcript/scan": () => json(draft), "/transcript/scan/confirm": () => json(imported) });
    start();
    const dialog = await screen.findByRole("dialog");
    expect(await within(dialog).findByText("Bunlara bak (1)")).toBeInTheDocument();
    expect(within(dialog).getByRole("img", { name: "CS 201 satırının resmi" })).toBeInTheDocument();
    expect(within(dialog).getByRole("status")).toHaveTextContent("3,50, belgede ise 3,35");
    expect(calls.map((call) => call.url)).toEqual(["/transcript/scan"]);

    fireEvent.change(within(dialog).getByLabelText("CS 201 notu"), { target: { value: "A-" } });
    expect(within(dialog).getByRole("status")).toHaveTextContent("3,35. Belgedekiyle aynı.");
    fireEvent.click(within(dialog).getByRole("button", { name: "2 dersi kaydet" }));
    expect(await screen.findByText("saved 2")).toBeInTheDocument();
    expect(calls[1]).toEqual({
      url: "/transcript/scan/confirm",
      body: { filename: "t.pdf", program: "CS", first_term: "202301", courses: [{ code: "CS 201", grade: "A-" }, { code: "MATH 101", grade: "B" }] },
    });
    expect(picture.releasePictures).toHaveBeenCalled();
  });

  it("does not save an unfinished row, and keeps corrections when saving fails", async () => {
    picture.hasReadableText.mockResolvedValue(false);
    serve({
      "/transcript/scan": () => json({ ...draft, courses: [course("CS 201", "", ["grade"], 0)] }),
      "/transcript/scan/confirm": () => json({}, 500),
    });
    start();
    const save = await screen.findByRole("button", { name: "1 dersi kaydet" });
    expect(save).toBeDisabled();
    fireEvent.change(screen.getByLabelText("CS 201 notu"), { target: { value: "B+" } });
    fireEvent.click(save);
    expect(await screen.findByText(/Kaydedemedim/)).toBeInTheDocument();
    expect(screen.getByLabelText("CS 201 notu")).toHaveValue("B+");
  });

  it("reads the picture when the server finds no course, and saves nothing on cancel", async () => {
    picture.hasReadableText.mockResolvedValue(true);
    serve({
      "/transcript": () => json({ detail: "No courses were recognised in this transcript" }, 422),
      "/transcript/scan": () => json(draft),
    });
    start();
    fireEvent.click(await screen.findByRole("button", { name: "2 dersi kaydet" }).then(() => screen.getByText("Vazgeç")));
    await waitFor(() => expect(screen.getByText("cancelled")).toBeInTheDocument());
    expect(calls.map((call) => call.url)).toEqual(["/transcript", "/transcript/scan"]);
  });

  it("tells a connection problem from an unreadable picture", async () => {
    picture.hasReadableText.mockResolvedValue(false);
    serve({ "/transcript/scan": () => { throw new TypeError("network"); } });
    start();
    expect(await screen.findByText(/failed: Şu an bunu yapamadım/)).toBeInTheDocument();
  });

  it("removes student and identity numbers before anything is sent", () => {
    expect(withoutPersonalNumbers("Student 00099999 CS 201 2023-2024 3.00")).toBe("Student # CS 201 2023-2024 3.00");
  });
});
