import { API_URL, authHeaders } from "@/lib/api";
import type { TranslationKey } from "@/localization/resources";

/** The team's sprint board (server/modules/project_board.py). Administrators only. */

export const OWNERS = ["selman", "korhan", "claude"] as const;
export type Owner = (typeof OWNERS)[number];
export const OWNER_NAME: Record<Owner, string> = { selman: "Selman", korhan: "Korhan", claude: "Claude Code" };

export const STATUSES = ["todo", "in_progress", "review", "blocked", "done"] as const;
export type Status = (typeof STATUSES)[number];
export const STATUS_LABEL: Record<Status, TranslationKey> = {
  todo: "scrum.statusTodo",
  in_progress: "scrum.statusInProgress",
  review: "scrum.statusReview",
  blocked: "scrum.statusBlocked",
  done: "scrum.statusDone",
};

export const TASK_TYPES = ["iteration", "decision", "run", "buffer"] as const;
export type TaskType = (typeof TASK_TYPES)[number];
export const TYPE_LABEL: Record<TaskType, TranslationKey> = {
  iteration: "scrum.typeIteration",
  decision: "scrum.typeDecision",
  run: "scrum.typeRun",
  buffer: "scrum.typeBuffer",
};

export interface TaskFields {
  title: string;
  description: string;
  done_when: string;
  epic: string;
  type: TaskType;
  status: Status;
  owners: Owner[];
  points: number;
  sprint: string | null;
  depends_on: string[];
}
export interface Task extends TaskFields {
  id: string;
  updated_at?: string;
  updated_by?: string;
}

export interface SprintFields {
  name: string;
  goal: string;
  release: string;
  start: string | null;
  end: string | null;
}
export interface Sprint extends SprintFields {
  id: string;
}

export interface Board {
  sprints: Sprint[];
  tasks: Task[];
}

/** Why the server refused a change, in the reader's language. */
const REFUSAL: Record<string, TranslationKey> = {
  decision_owner: "scrum.errorDecisionOwner",
  sprint_dates: "scrum.errorSprintDates",
  unknown_sprint: "scrum.errorUnknownSprint",
  unknown_dependency: "scrum.errorUnknownDependency",
  not_found: "scrum.errorNotFound",
  invalid_field: "scrum.errorInvalid",
};

export class BoardRequestError extends Error {
  constructor(readonly messageKey: TranslationKey) {
    super(messageKey);
  }
}

async function send<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const response = await fetch(`${API_URL}/scrum${path}`, {
    method,
    headers: body === undefined ? authHeaders() : authHeaders({ "Content-Type": "application/json" }),
    body: body === undefined ? undefined : JSON.stringify(body),
  }).catch(() => null);
  if (!response) throw new BoardRequestError("scrum.errorNetwork");
  if (response.status === 401 || response.status === 403) throw new BoardRequestError("scrum.errorAccess");
  if (!response.ok) {
    const detail = ((await response.json().catch(() => ({}))) as { detail?: string }).detail ?? "";
    throw new BoardRequestError(REFUSAL[detail] ?? "scrum.errorSave");
  }
  return response.status === 204 ? (undefined as T) : ((await response.json()) as T);
}

export const boardApi = {
  load: () => send<Board>("/board"),
  createTask: (task: TaskFields) => send<Task>("/tasks", "POST", task),
  updateTask: (id: string, changes: Partial<TaskFields>) => send<Task>(`/tasks/${encodeURIComponent(id)}`, "PATCH", changes),
  deleteTask: (id: string) => send<void>(`/tasks/${encodeURIComponent(id)}`, "DELETE"),
  createSprint: (sprint: SprintFields) => send<Sprint>("/sprints", "POST", sprint),
  updateSprint: (id: string, changes: Partial<SprintFields>) => send<Sprint>(`/sprints/${encodeURIComponent(id)}`, "PATCH", changes),
  deleteSprint: (id: string) => send<void>(`/sprints/${encodeURIComponent(id)}`, "DELETE"),
};

/** Local calendar day as YYYY-MM-DD, comparable with the API's dates. */
export function isoDay(date = new Date()): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

/** The sprint running today; between sprints, the next one; after the last one, that last one. */
export function currentSprint(sprints: Sprint[], today = isoDay()): Sprint | undefined {
  const dated = sprints.filter((sprint) => sprint.start);
  const running = dated.filter((sprint) => sprint.start! <= today && (!sprint.end || today <= sprint.end));
  // Sprints share their changeover day; the one that starts then is the current one.
  return running.at(-1) ?? dated.find((sprint) => sprint.start! > today) ?? dated.at(-1) ?? sprints[0];
}

export function daysBetween(from: string, to: string): number {
  return Math.round((Date.parse(to) - Date.parse(from)) / 86_400_000);
}

/** Dependencies that are not finished yet. */
export function waitingFor(task: Task, tasks: Task[]): string[] {
  if (task.status === "done") return [];
  return task.depends_on.filter((id) => tasks.find((other) => other.id === id)?.status !== "done");
}

export function matches(task: Task, owner: Owner | null, query: string): boolean {
  if (owner && !task.owners.includes(owner)) return false;
  const needle = query.trim().toLocaleLowerCase("tr");
  return !needle || `${task.id} ${task.title} ${task.epic}`.toLocaleLowerCase("tr").includes(needle);
}
