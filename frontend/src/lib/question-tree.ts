import type { TreeQuestion } from "@/lib/api";

/** Never more than this many: a short list is read, a long one is skipped. */
const MAX_FOLLOW_UPS = 3;

export interface NextQuestions {
  questions: string[];
  /** The sentence above the buttons. "topic": this topic is finished, only other main questions are left. */
  label: "chat.nextLabel" | "chat.nextTopicLabel" | "chat.startersLabel";
}

interface Turn {
  role: "user" | "assistant";
  content: string;
  treeNode?: string | null;
  offerMain?: boolean;
  needsProfile?: boolean;
  needsCourseHistory?: boolean;
}

const rootOf = (id: string) => id.split(".")[0];

/** How many levels two nodes share: a child of the current question is nearer than its sibling. */
function closeness(a: string, b: string): number {
  const [left, right] = [a.split("."), b.split(".")];
  let depth = 0;
  while (depth < left.length && left[depth] === right[depth]) depth++;
  return depth;
}

/**
 * What to suggest after the last answer. Follow-ups of the current question come first, then the open
 * branches of the same main question, then the other main questions. Questions already asked are left
 * out, so clicking alone walks the whole tree. Null: the last answer is not part of the tree.
 */
export function nextQuestions(tree: TreeQuestion[], turns: Turn[], locale: "tr" | "en"): NextQuestions | null {
  const last = turns.at(-1);
  if (!tree.length || last?.role !== "assistant" || last.needsProfile || last.needsCourseHistory) return null;
  const byText = (text: string) => tree.find((node) => node.question.tr === text || node.question.en === text)?.id;
  const nodeAt = (index: number) =>
    turns[index].treeNode ?? (turns[index - 1]?.role === "user" ? byText(turns[index - 1].content) : undefined);

  const current = nodeAt(turns.length - 1);
  if (!current && !last.offerMain) return null;
  const asked = new Set(turns.flatMap((turn, index) => (turn.role === "assistant" ? (nodeAt(index) ?? []) : [])));

  // Keep the language of the question that was asked; a click is a question in that language too.
  const question = turns.at(-2)?.content;
  const language = tree.some((node) => node.question.tr === question) ? "tr" : tree.some((node) => node.question.en === question) ? "en" : locale;

  const open = tree.filter((node) => !asked.has(node.id));
  const followUps = current
    ? open
        .filter((node) => node.parent !== null && rootOf(node.id) === rootOf(current) && asked.has(node.parent))
        .sort((a, b) => closeness(b.id, current) - closeness(a.id, current))
    : [];
  const mains = tree.filter((node) => node.parent === null && node.id !== (current && rootOf(current)));
  const freshMains = mains.filter((node) => !asked.has(node.id));
  // A main question that was left early comes back while some of its follow-ups are still open.
  const unfinished = mains.filter((node) => asked.has(node.id) && open.some((other) => rootOf(other.id) === node.id));
  const others = freshMains.length ? freshMains : unfinished;

  const chosen = followUps.length ? [...followUps.slice(0, MAX_FOLLOW_UPS), ...others.slice(0, 1)] : others;
  if (!chosen.length) return null;
  return {
    questions: chosen.map((node) => node.question[language]),
    label: followUps.length ? "chat.nextLabel" : current ? "chat.nextTopicLabel" : "chat.startersLabel",
  };
}
