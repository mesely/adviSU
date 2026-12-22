import { useState, type FormEvent } from "react";
import { IconPlus, IconTrash } from "@/components/icons";
import { Button } from "@/components/ui/button";
import ConfirmDialog from "@/components/ui/confirm-dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Bar } from "@/components/ui/kit";
import { useLocale } from "@/contexts/LocaleContext";
import type { BoardActions } from "@/hooks/board";
import type { Board, Sprint, SprintFields } from "@/lib/board";

const EMPTY: SprintFields = { name: "", goal: "", release: "", start: null, end: null };

export default function SprintsView({ board, actions }: { board: Board; actions: BoardActions }) {
  const { t } = useLocale();
  const [adding, setAdding] = useState(false);
  const [removing, setRemoving] = useState<Sprint | null>(null);

  return (
    <div className="space-y-4">
      {adding ? (
        <SprintForm
          initial={EMPTY}
          saveLabel={t("scrum.addSprint")}
          onCancel={() => setAdding(false)}
          onSave={async (fields) => {
            const saved = await actions.saveSprint(null, fields);
            if (saved) setAdding(false);
            return saved;
          }}
        />
      ) : (
        <Button onClick={() => setAdding(true)}>
          <IconPlus /> {t("scrum.newSprint")}
        </Button>
      )}
      {board.sprints.map((sprint) => {
        const tasks = board.tasks.filter((task) => task.sprint === sprint.id);
        const done = tasks.filter((task) => task.status === "done").length;
        return (
          <SprintForm
            // Remount with the saved values after an edit elsewhere.
            key={`${sprint.id}:${JSON.stringify(sprint)}`}
            title={sprint.name}
            progress={{ done, total: tasks.length }}
            initial={sprint}
            saveLabel={t("scrum.save")}
            onSave={(fields) => actions.saveSprint(sprint.id, fields)}
            onDelete={() => setRemoving(sprint)}
          />
        );
      })}
      <ConfirmDialog
        open={removing !== null}
        title={t("scrum.deleteSprintTitle", { name: removing?.name ?? "" })}
        description={t("scrum.deleteSprintBody")}
        confirmLabel={t("scrum.delete")}
        destructive
        onCancel={() => setRemoving(null)}
        onConfirm={() => {
          if (removing) void actions.removeSprint(removing.id);
          setRemoving(null);
        }}
      />
    </div>
  );
}

function SprintForm({
  title,
  initial,
  progress,
  saveLabel,
  onSave,
  onCancel,
  onDelete,
}: {
  title?: string;
  initial: SprintFields;
  progress?: { done: number; total: number };
  saveLabel: string;
  onSave: (fields: SprintFields) => Promise<boolean>;
  onCancel?: () => void;
  onDelete?: () => void;
}) {
  const { t } = useLocale();
  const [fields, setFields] = useState<SprintFields>({
    name: initial.name,
    goal: initial.goal,
    release: initial.release,
    start: initial.start,
    end: initial.end,
  });
  const [saving, setSaving] = useState(false);
  const changed = (Object.keys(fields) as Array<keyof SprintFields>).some((key) => fields[key] !== initial[key]);
  const wrongOrder = !!fields.start && !!fields.end && fields.end < fields.start;
  const prefix = title ?? "new";
  const set = (key: keyof SprintFields, value: string) =>
    setFields((current) => ({ ...current, [key]: key === "start" || key === "end" ? value || null : value }));

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    await onSave(fields);
    setSaving(false);
  }

  const field = (key: keyof SprintFields, label: string, type = "text", required = false) => (
    <div className="min-w-0 space-y-1.5">
      <Label htmlFor={`${prefix}-${key}`}>{label}</Label>
      <Input id={`${prefix}-${key}`} type={type} required={required} value={fields[key] ?? ""} onChange={(event) => set(key, event.target.value)} />
    </div>
  );

  return (
    <form onSubmit={submit} aria-label={title ?? t("scrum.newSprint")} className="surface-quiet p-5">
      {progress && (
        <div className="mb-4 flex items-center gap-4">
          <h3 className="text-title">{title}</h3>
          <div className="w-32">
            <Bar value={progress.done} max={progress.total} tone="done" />
          </div>
          <p className="tabular text-caption text-muted-foreground">{t("scrum.tasksDone", progress)}</p>
        </div>
      )}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-[1.2fr_1fr_1fr_1fr]">
        {field("name", t("scrum.sprintName"), "text", true)}
        {field("start", t("scrum.start"), "date")}
        {field("end", t("scrum.end"), "date")}
        {field("release", t("scrum.release"))}
        <div className="sm:col-span-2 lg:col-span-4">{field("goal", t("scrum.goal"))}</div>
      </div>
      {wrongOrder && (
        <p role="alert" className="mt-3 text-body-sm text-destructive-emphasis">
          {t("scrum.errorSprintDates")}
        </p>
      )}
      <div className="mt-4 flex items-center gap-2">
        <Button type="submit" size="sm" disabled={!changed || wrongOrder || saving}>
          {saveLabel}
        </Button>
        {onCancel && (
          <Button type="button" size="sm" variant="ghost" onClick={onCancel}>
            {t("common.cancel")}
          </Button>
        )}
        {onDelete && (
          <Button type="button" size="sm" variant="ghost" className="ml-auto" onClick={onDelete}>
            <IconTrash /> {t("scrum.delete")}
          </Button>
        )}
      </div>
    </form>
  );
}
