import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { IconClose, IconTrash } from "@/components/icons";
import { Button } from "@/components/ui/button";
import ConfirmDialog from "@/components/ui/confirm-dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useLocale } from "@/contexts/LocaleContext";
import type { BoardActions } from "@/hooks/board";
import { STATUSES, STATUS_LABEL, TASK_TYPES, TYPE_LABEL, type Board, type Task, type TaskFields } from "@/lib/board";
import { cn } from "@/lib/utils";
import { OwnerPicker, Select } from "./shared";

const AREA =
  "w-full rounded-xl border border-border-strong bg-card px-3.5 py-2.5 text-sm text-foreground shadow-xs hover:border-primary/40 focus-visible:border-ring focus-visible:ring-4 focus-visible:ring-ring/20";

/** Create or edit a task. A native modal dialog: focus stays inside and Escape closes it. */
export default function TaskDialog({
  task,
  board,
  actions,
  onClose,
}: {
  /** Without an id this is a new task. */
  task: TaskFields & { id?: string };
  board: Board;
  actions: BoardActions;
  onClose: () => void;
}) {
  const { t } = useLocale();
  const dialog = useRef<HTMLDialogElement>(null);
  const [fields, setFields] = useState<TaskFields>(() => ({
    title: task.title,
    description: task.description,
    done_when: task.done_when,
    epic: task.epic,
    type: task.type,
    status: task.status,
    owners: task.owners,
    points: task.points,
    sprint: task.sprint,
    depends_on: task.depends_on,
  }));
  const [saving, setSaving] = useState(false);
  const [confirming, setConfirming] = useState(false);

  useEffect(() => {
    const element = dialog.current!;
    element.showModal();
    // Closing (not just removing) the dialog returns focus to the card that opened it.
    return () => element.close();
  }, []);

  const set = <K extends keyof TaskFields>(key: K, value: TaskFields[K]) => setFields((current) => ({ ...current, [key]: value }));
  const refused = fields.type === "decision" && fields.owners.includes("claude");
  const others = board.tasks.filter((other) => other.id !== task.id && !fields.depends_on.includes(other.id));

  async function submit(event: FormEvent) {
    event.preventDefault();
    // Send only what changed, so a teammate's edit to another field of this task survives.
    const changes = task.id
      ? Object.fromEntries(Object.entries(fields).filter(([key, value]) => JSON.stringify(value) !== JSON.stringify(task[key as keyof TaskFields])))
      : fields;
    if (!Object.keys(changes).length) return onClose();
    setSaving(true);
    if (await actions.saveTask(task.id ?? null, changes)) onClose();
    else setSaving(false);
  }

  const row = (id: string, label: string, control: ReactNode, className?: string) => (
    <div className={cn("space-y-1.5", className)}>
      <Label htmlFor={`task-${id}`}>{label}</Label>
      {control}
    </div>
  );

  return (
    <dialog
      ref={dialog}
      aria-labelledby="task-dialog-title"
      onCancel={(event) => {
        // Escape answers the open question first, then closes the form.
        if (confirming) event.preventDefault();
      }}
      // `close` is asynchronous; ignore one that arrives after the dialog was opened again.
      onClose={() => !dialog.current?.open && onClose()}
      className="m-auto max-h-[min(52rem,92dvh)] w-[min(44rem,calc(100vw-1.5rem))] overflow-y-auto rounded-3xl border border-border bg-card p-0 text-card-foreground shadow-xl backdrop:bg-black/50"
    >
      <form onSubmit={submit} className="p-5 sm:p-6">
        <div className="flex items-center justify-between gap-4">
          <h2 id="task-dialog-title" className="text-title-lg">
            {task.id ?? t("scrum.newTask")}
          </h2>
          <button type="button" onClick={onClose} aria-label={t("scrum.close")} className="util-btn w-9">
            <IconClose className="h-4 w-4" />
          </button>
        </div>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          {row(
            "title",
            t("scrum.taskTitle"),
            <textarea id="task-title" required rows={2} maxLength={300} value={fields.title} onChange={(e) => set("title", e.target.value)} className={AREA} />,
            "sm:col-span-2",
          )}
          <div className="space-y-1.5 sm:col-span-2">
            <p className="text-sm font-medium">{t("scrum.owners")}</p>
            <OwnerPicker labelled task={fields} onChange={(owners) => set("owners", owners)} />
            {refused && (
              <p role="alert" className="text-body-sm text-destructive-emphasis">
                {t("scrum.errorDecisionOwner")}
              </p>
            )}
          </div>
          {row(
            "type",
            t("scrum.type"),
            <Select id="task-type" value={fields.type} onChange={(e) => set("type", e.target.value as TaskFields["type"])} className="w-full">
              {TASK_TYPES.map((type) => (
                <option key={type} value={type}>
                  {t(TYPE_LABEL[type])}
                </option>
              ))}
            </Select>,
          )}
          {row(
            "status",
            t("scrum.status"),
            <Select id="task-status" value={fields.status} onChange={(e) => set("status", e.target.value as TaskFields["status"])} className="w-full">
              {STATUSES.map((status) => (
                <option key={status} value={status}>
                  {t(STATUS_LABEL[status])}
                </option>
              ))}
            </Select>,
          )}
          {row(
            "sprint",
            t("scrum.sprint"),
            <Select id="task-sprint" value={fields.sprint ?? ""} onChange={(e) => set("sprint", e.target.value || null)} className="w-full">
              <option value="">{t("scrum.noSprint")}</option>
              {board.sprints.map((sprint) => (
                <option key={sprint.id} value={sprint.id}>
                  {sprint.name}
                </option>
              ))}
            </Select>,
          )}
          {row(
            "points",
            t("scrum.pointsLabel"),
            <Input id="task-points" type="number" min={0} max={21} value={fields.points} onChange={(e) => set("points", Number(e.target.value))} />,
          )}
          {row(
            "epic",
            t("scrum.epic"),
            <>
              <Input id="task-epic" list="task-epics" maxLength={60} value={fields.epic} onChange={(e) => set("epic", e.target.value)} />
              <datalist id="task-epics">
                {[...new Set(board.tasks.map((other) => other.epic).filter(Boolean))].sort().map((epic) => (
                  <option key={epic} value={epic} />
                ))}
              </datalist>
            </>,
            "sm:col-span-2",
          )}
          {row(
            "depends",
            t("scrum.dependsOn"),
            <>
              <Select id="task-depends" value="" onChange={(e) => e.target.value && set("depends_on", [...fields.depends_on, e.target.value])} className="w-full">
                <option value="">{t("scrum.addDependency")}</option>
                {others.map((other) => (
                  <option key={other.id} value={other.id}>
                    {`${other.id} · ${other.title.slice(0, 90)}`}
                  </option>
                ))}
              </Select>
              {fields.depends_on.length > 0 && (
                <ul className="flex flex-wrap gap-1.5 pt-1">
                  {fields.depends_on.map((id) => (
                    <li key={id}>
                      <button
                        type="button"
                        aria-label={t("scrum.removeDependency", { id })}
                        onClick={() => set("depends_on", fields.depends_on.filter((other) => other !== id))}
                        className="inline-flex h-8 items-center gap-1.5 rounded-full bg-muted px-3 font-ledger text-caption hover:bg-border"
                      >
                        {id} <IconClose className="h-3 w-3" />
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </>,
            "sm:col-span-2",
          )}
          {row(
            "done",
            t("scrum.doneWhen"),
            <textarea id="task-done" rows={2} maxLength={1000} value={fields.done_when} onChange={(e) => set("done_when", e.target.value)} className={AREA} />,
            "sm:col-span-2",
          )}
          {row(
            "description",
            t("scrum.notes"),
            <textarea id="task-description" rows={4} maxLength={5000} value={fields.description} onChange={(e) => set("description", e.target.value)} className={AREA} />,
            "sm:col-span-2",
          )}
        </div>
        <div className="mt-6 flex items-center gap-2">
          <Button type="submit" disabled={saving || refused || !fields.title.trim()}>
            {task.id ? t("scrum.save") : t("scrum.addTask")}
          </Button>
          <Button type="button" variant="ghost" onClick={onClose}>
            {t("common.cancel")}
          </Button>
          {task.id && (
            <Button type="button" variant="ghost" className="ml-auto" onClick={() => setConfirming(true)}>
              <IconTrash /> {t("scrum.delete")}
            </Button>
          )}
        </div>
      </form>
      <ConfirmDialog
        open={confirming}
        title={t("scrum.deleteTaskTitle", { id: task.id ?? "" })}
        description={t("scrum.deleteTaskBody")}
        confirmLabel={t("scrum.delete")}
        destructive
        onCancel={() => setConfirming(false)}
        onConfirm={async () => {
          setConfirming(false);
          if (task.id && (await actions.removeTask(task.id))) onClose();
        }}
      />
    </dialog>
  );
}
