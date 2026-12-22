import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, screen } from "@testing-library/react";
import ChatMessages, { type Message } from "@/components/chat/ChatMessages";
import type { TreeQuestion } from "@/lib/api";
import { nextQuestions } from "@/lib/question-tree";
import { localizedContent } from "@/localization/resources";
import { renderApp } from "./render";

const tree: TreeQuestion[] = JSON.parse(readFileSync(resolve(__dirname, "../../../data/question_tree/tree.json"), "utf8")).nodes;
const text = (id: string, language: "tr" | "en" = "tr") => tree.find((node) => node.id === id)!.question[language];
const turn = (id: string, language: "tr" | "en" = "tr"): Message[] => [
  { id: `q-${id}`, role: "user", content: text(id, language) },
  { id: `a-${id}`, role: "assistant", content: "Cevap", treeNode: id },
];

describe("next questions", () => {
  it("starts from the main questions of the tree", () => {
    for (const language of ["tr", "en"] as const) {
      const mains = tree.filter((node) => node.parent === null).map((node) => node.question[language]);
      expect(localizedContent.starters(language).map(([, prompt]) => prompt).sort()).toEqual([...mains].sort());
    }
  });

  it.each([0, 1, 2, 3])("reaches all 28 questions by clicking alone (order %i)", (order) => {
    const turns: Message[] = [];
    const seen = new Set<string>();
    let question: string | undefined = text(["graduation", "roadmap", "term", "gpa"][order]);
    for (let clicks = 0; question && clicks < 60; clicks++) {
      const id = tree.find((node) => node.question.tr === question)!.id;
      seen.add(id);
      turns.push(...turn(id));
      const questions: string[] = nextQuestions(tree, turns, "tr")?.questions ?? [];
      expect(questions.length).toBeLessThanOrEqual(4);
      question = questions[(clicks * order) % (questions.length || 1)];
    }
    expect(seen.size).toBe(28);
    expect(question).toBeUndefined();
  });

  it("puts the follow-up of the current question first and keeps the language of the question", () => {
    expect(nextQuestions(tree, [...turn("gpa", "en"), ...turn("gpa.target", "en")], "tr")!.questions[0]).toBe(text("gpa.target.terms", "en"));
  });

  it("works on a reopened chat, which has no node ids", () => {
    const reopened = [...turn("graduation"), ...turn("graduation.required")].map(({ treeNode: _node, ...message }) => message);
    expect(nextQuestions(tree, reopened, "tr")!.questions[0]).toBe(text("graduation.required.now"));
  });

  it("suggests nothing for other questions or while the profile is missing", () => {
    const other: Message[] = [{ id: "1", role: "user", content: "CS 306 nedir?" }, { id: "2", role: "assistant", content: "Bir ders." }];
    expect(nextQuestions(tree, other, "tr")).toBeNull();
    const waiting = turn("roadmap");
    waiting[1].needsProfile = true;
    expect(nextQuestions(tree, waiting, "tr")).toBeNull();
  });

  it("shows buttons under the last answer only, and a click asks the question", () => {
    const onAskAgain = vi.fn();
    renderApp(<ChatMessages messages={[...turn("term"), ...turn("term.why")]} tree={tree} onAskAgain={onAskAgain} />);
    expect(screen.getAllByRole("group", { name: "Sırada bunları sorabilirsin" })).toHaveLength(1);
    fireEvent.click(screen.getByRole("button", { name: text("term.why.swap") }));
    expect(onAskAgain).toHaveBeenCalledWith(text("term.why.swap"));
  });
});
