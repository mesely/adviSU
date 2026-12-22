import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { useLocale } from "@/contexts/LocaleContext";
import {
  BoardRequestError,
  boardApi,
  type Board,
  type Sprint,
  type SprintFields,
  type Task,
  type TaskFields,
} from "@/lib/board";
import type { TranslationKey } from "@/localization/resources";

export interface BoardActions {
  saveTask: (id: string | null, fields: Partial<TaskFields>) => Promise<boolean>;
  removeTask: (id: string) => Promise<boolean>;
  saveSprint: (id: string | null, fields: SprintFields) => Promise<boolean>;
  removeSprint: (id: string) => Promise<boolean>;
}

const messageKey = (error: unknown): TranslationKey =>
  error instanceof BoardRequestError ? error.messageKey : "scrum.errorSave";

const byStart = (a: Sprint, b: Sprint) => (a.start ?? "9999").localeCompare(b.start ?? "9999") || a.id.localeCompare(b.id);
const swap = <T extends { id: string }>(rows: T[], next: T) => rows.map((row) => (row.id === next.id ? next : row));

/** Loads the board and keeps it current: again on every return to the tab, so a teammate's edits show up. */
export function useBoard() {
  const { t } = useLocale();
  const [board, setBoard] = useState<Board | null>(null);
  const [error, setError] = useState<TranslationKey | null>(null);

  const reload = useCallback(async () => {
    try {
      setBoard(await boardApi.load());
      setError(null);
    } catch (reason) {
      setError(messageKey(reason));
    }
  }, []);

  useEffect(() => {
    void reload();
    const onVisible = () => document.visibilityState === "visible" && void reload();
    document.addEventListener("visibilitychange", onVisible);
    return () => document.removeEventListener("visibilitychange", onVisible);
  }, [reload]);

  /** Runs a change; on refusal says why and shows the server's version again. */
  async function attempt(change: () => Promise<void>): Promise<boolean> {
    try {
      await change();
      return true;
    } catch (reason) {
      toast.error(t(messageKey(reason)));
      void reload();
      return false;
    }
  }

  const patch = (update: (current: Board) => Board) => setBoard((current) => current && update(current));

  const actions: BoardActions = {
    saveTask: (id, fields) =>
      attempt(async () => {
        if (id === null) {
          const created = await boardApi.createTask(fields as TaskFields);
          patch((current) => ({ ...current, tasks: [...current.tasks, created] }));
          return;
        }
        // Shown at once; `attempt` restores the server's version if it is refused.
        patch((current) => ({ ...current, tasks: current.tasks.map((task) => (task.id === id ? { ...task, ...fields } : task)) }));
        const saved: Task = await boardApi.updateTask(id, fields);
        patch((current) => ({ ...current, tasks: swap(current.tasks, saved) }));
      }),
    removeTask: (id) =>
      attempt(async () => {
        await boardApi.deleteTask(id);
        patch((current) => ({
          ...current,
          tasks: current.tasks
            .filter((task) => task.id !== id)
            .map((task) => ({ ...task, depends_on: task.depends_on.filter((other) => other !== id) })),
        }));
      }),
    saveSprint: (id, fields) =>
      attempt(async () => {
        const saved = id === null ? await boardApi.createSprint(fields) : await boardApi.updateSprint(id, fields);
        patch((current) => ({
          ...current,
          sprints: (id === null ? [...current.sprints, saved] : swap(current.sprints, saved)).sort(byStart),
        }));
      }),
    removeSprint: (id) =>
      attempt(async () => {
        await boardApi.deleteSprint(id);
        patch((current) => ({
          sprints: current.sprints.filter((sprint) => sprint.id !== id),
          tasks: current.tasks.map((task) => (task.sprint === id ? { ...task, sprint: null } : task)),
        }));
      }),
  };

  return { board, error, reload, actions };
}
