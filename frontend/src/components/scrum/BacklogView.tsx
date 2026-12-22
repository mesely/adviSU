import { IconPlus } from "@/components/icons";
import { Button } from "@/components/ui/button";
import { useLocale } from "@/contexts/LocaleContext";
import type { BoardActions } from "@/hooks/board";
import { TYPE_LABEL, matches, waitingFor, type Board, type Owner, type Task } from "@/lib/board";
import { OwnerPicker, Select, StatusSelect, useDates } from "./shared";

interface Props {
  board: Board;
  owner: Owner | null;
  query: string;
  actions: BoardActions;
  onOpen: (task: Task) => void;
  onNew: (sprint: string | null) => void;
}

/** Every task, grouped by sprint. Owner, status and sprint change in place. */
export default function BacklogView({ board, owner, query, actions, onOpen, onNew }: Props) {
  const { t } = useLocale();
  const dates = useDates();
  const groups = [
    ...board.sprints.map((sprint) => ({ id: sprint.id as string | null, name: sprint.name, when: dates.range(sprint.start, sprint.end) })),
    { id: null, name: t("scrum.noSprint"), when: t("scrum.noSprintHint") },
  ];
  const filtered = board.tasks.filter((task) => matches(task, owner, query));

  return (
    <div className="space-y-7">
      {filtered.length === 0 && <p className="text-body text-muted-foreground">{t("scrum.noMatch")}</p>}
      {groups.map((group) => {
        const tasks = filtered.filter((task) => task.sprint === group.id);
        if (!tasks.length && (owner || query)) return null;
        const headingId = `backlog-${group.id ?? "none"}`;
        return (
          <section key={headingId} aria-labelledby={headingId}>
            <div className="mb-2.5 flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 id={headingId} className="text-title">
                  {group.name}
                </h3>
                <p className="text-caption text-muted-foreground">{group.when}</p>
              </div>
              <Button size="sm" variant="ghost" onClick={() => onNew(group.id)}>
                <IconPlus /> {t("scrum.newTask")}
              </Button>
            </div>
            {tasks.length === 0 ? (
              <p className="rounded-2xl border border-dashed border-border-strong/70 px-5 py-4 text-body-sm text-muted-foreground">{t("scrum.emptySprint")}</p>
            ) : (
              <ul className="surface-quiet divide-y divide-border">
                {tasks.map((task) => {
                  const waiting = waitingFor(task, board.tasks);
                  return (
                    <li key={task.id} className="flex flex-wrap items-center gap-x-4 gap-y-3 px-4 py-3 lg:flex-nowrap">
                      <button type="button" onClick={() => onOpen(task)} className="group min-w-0 flex-1 basis-full text-left lg:basis-0">
                        <span className="flex flex-wrap items-center gap-x-2 text-caption text-muted-foreground">
                          <span className="font-ledger">{task.id}</span>
                          <span>{t(TYPE_LABEL[task.type])}</span>
                          {task.points > 0 && <span className="tabular">{t("scrum.points", { points: task.points })}</span>}
                          {waiting.length > 0 && <span>{t("scrum.waitsFor", { ids: waiting.join(", ") })}</span>}
                        </span>
                        <span className="mt-0.5 block text-body-sm font-medium text-foreground group-hover:text-primary-emphasis">{task.title}</span>
                      </button>
                      <OwnerPicker task={task} onChange={(owners) => void actions.saveTask(task.id, { owners })} />
                      <StatusSelect task={task} onChange={(status) => void actions.saveTask(task.id, { status })} className="w-36" />
                      <Select
                        aria-label={t("scrum.sprintOf", { id: task.id })}
                        value={task.sprint ?? ""}
                        onChange={(event) => void actions.saveTask(task.id, { sprint: event.target.value || null })}
                        className="w-32"
                      >
                        <option value="">{t("scrum.noSprint")}</option>
                        {board.sprints.map((sprint) => (
                          <option key={sprint.id} value={sprint.id}>
                            {sprint.name}
                          </option>
                        ))}
                      </Select>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>
        );
      })}
    </div>
  );
}
