import { afterEach, describe, expect, it, vi } from "vitest";
import { fireEvent, screen, within } from "@testing-library/react";
import AppShell from "@/components/layout/AppShell";
import AnswerTrace from "@/components/chat/AnswerTrace";
import QuestionTreePage from "@/screens/QuestionTreePage";
import { renderApp } from "./render";

const node = (id: string, parent: string | null, question: string) => ({
  id, parent, question: { tr: question, en: question }, sources: ["data/schedule/"], model_role: "none",
  engine: { file: "server/modules/advising_answers.py", function: `answer_${id}`, line: 12 }, ideal_answer: { tr: "", en: "" },
});
const NODES = [node("gpa", null, "Ana soru"), node("gpa.target", "gpa", "Dal"), node("gpa.target.terms", "gpa.target", "Devam sorusu")];

function answerWith(status: number, body: unknown) {
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } })));
}

afterEach(() => vi.unstubAllGlobals());

describe("question tree page", () => {
  it("shows every question and, for the chosen one, the code that computes it", async () => {
    answerWith(200, { nodes: NODES });
    renderApp(<QuestionTreePage />, { role: "admin" });
    fireEvent.click(await screen.findByRole("button", { name: "Devam sorusu" }, { timeout: 5000 }));
    expect(screen.getByRole("button", { name: "Devam sorusu" })).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByRole("button", { name: "Ana soru" })).toHaveAttribute("aria-pressed", "false");
    expect(screen.getAllByText(/answer_gpa\.target\.terms\(\)/).length).toBeGreaterThan(0);
    expect(screen.getAllByText("Henüz yazılmadı.").length).toBeGreaterThan(0);
  });

  it("says who may open it when the server refuses", async () => {
    answerWith(403, { detail: "Access denied" });
    renderApp(<QuestionTreePage />, { role: "student" });
    expect(await screen.findByText("Soru ağacı açılamadı", {}, { timeout: 5000 })).toBeInTheDocument();
  });
});

describe("answer trace", () => {
  it("names the code, the sources and the model's part", () => {
    renderApp(
      <AnswerTrace
        trace={{
          node: "gpa", sources: ["degree_requirements/CS/202301.jsonl"],
          steps: [{ kind: "rule", label: { tr: "GPA hesaplar", en: "Computes the GPA" }, file: "server/modules/mongodb.py", function: "compute_gpa", line: 450, count: 1 }],
          model: { role: "none", label: "Llama 3.1 8B", model: "x" },
        }}
      />,
    );
    expect(screen.getByText("GPA hesaplar")).toBeInTheDocument();
    expect(screen.getByText(/mongodb\.py:450 · compute_gpa\(\)/)).toBeInTheDocument();
    expect(screen.getByText("Yok. Cevabın tamamını kod yazdı.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "gpa" })).toHaveAttribute("href", "/dev/questions#gpa");
  });
});

describe("left menu", () => {
  it("collapses to icons that keep their names, and remembers it", () => {
    const view = renderApp(<AppShell title="x">y</AppShell>, { role: "student" });
    fireEvent.click(screen.getByRole("button", { name: "Menüyü daralt" }));
    const rail = screen.getAllByRole("navigation", { name: "Ana gezinme" })[0];
    expect(within(rail).getByRole("link", { name: "Dersler" })).toBeInTheDocument();
    view.unmount();
    renderApp(<AppShell title="x">y</AppShell>, { role: "student" });
    expect(screen.getByRole("button", { name: "Menüyü genişlet" })).toHaveAttribute("aria-expanded", "false");
  });
});
