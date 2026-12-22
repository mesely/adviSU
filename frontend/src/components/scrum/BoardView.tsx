import { useState } from "react";
import { IconClock, IconPlus } from "@/components/icons";
import { Button } from "@/components/ui/button";
import { Pill } from "@/components/ui/kit";
import { useLocale } from "@/contexts/LocaleContext";
import type { BoardActions } from "@/hooks/board";
import {
  OWNERS,
  OWNER_NAME,
  STATUSES,
  STATUS_LABEL,
  TYPE_LABEL,
  currentSprint,
  daysBetween,
  isoDay,
  matches,
  waitingFor,
  type Board,
  type Owner,
  type Sprint,
  type Status,
  type Task,
} from "@/lib/board";
import { cn } from "@/lib/utils";
import { OwnerBadge, Select, StatusSelect, useDates } from "./shared";

interface Props {
  board: Board;
  owner: Owner | null;
  query: string;
  actions: BoardActions;
  onOpen: (task: Task) => void;
  onNew: (sprint: string | null) => void;
}

/** One sprint as columns. Cards move by drag and drop, or with the status menu on each card. */
export default function BoardView({ board, owner, query, actions, onOpen, onNew }: Props) {
  const { t } = useLocale();
  const [picked, setPicked] = useState<string | null>(null);
  const [over, setOver] = useState<Status | null>(null);
  const sprint = board.sprints.find((row) => row.id === picked) ?? currentSprint(board.sprints);
  if (!sprint) return <p className="text-body text-muted-foreground">{t("scrum.noSprints")}</p>;

  const inSprint = board.tasks.filter((task) => task.sprint === sprint.id);
  const shown = inSprint.filter((task) => matches(task, owner, query));

  function drop(status: Status, id: string) {
    setOver(null);
    const task = board.tasks.find((row) => row.id === id);
    if (task && task.status !== status) void actions.saveTask(id, { status });
  }

  return (
    <>
      <div className="flex flex-wrap items-center gap-3">
        <Select aria-label={t("scrum.sprint")} value={sprint.id} onChange={(event) => setPicked(event.target.value)} className="min-w-40">
          {board.sprints.map((row) => (
            <option key={row.id} value={row.id}>
              {row.name}
            </option>
          ))}
        </Select>
        <Button size="sm" onClick={() => onNew(sprint.id)}>
          <IconPlus /> {t("scrum.newTask")}
        </Button>
      </div>
      <SprintSummary sprint={sprint} tasks={inSprint} />

      <div className="-mx-4 mt-5 overflow-x-auto px-4 pb-4 scrollbar-thin md:-mx-6 md:px-6">
        <div className="grid min-w-[70rem] grid-cols-5 gap-3">
          {STATUSES.map((status) => {
            const cards = shown.filter((task) => task.status === status);
            return (
              <section
                key={status}
                aria-label={t(STATUS_LABEL[status])}
                onDragOver={(event) => {
                  event.preventDefault();
                  setOver(status);
                }}
                onDragLeave={(event) => {
                  if (!event.currentTarget.contains(event.relatedTarget as Node)) setOver(null);
                }}
                onDrop={(event) => {
                  event.preventDefault();
                  drop(status, event.dataTransfer.getData("text/plain"));
                }}
                className={cn(
                  "min-h-56 rounded-2xl bg-muted/60 p-2.5 ring-inset transition-shadow duration-fast",
                  over === status && "ring-2 ring-primary",
                )}
              >
                <h3 className="flex items-center justify-between px-1.5 pb-2.5 pt-1 text-body-sm font-semibold">
                  {t(STATUS_LABEL[status])}
                  <span className="tabular text-caption text-muted-foreground">{cards.length}</span>
                </h3>
                <ul className="space-y-2.5">
                  {cards.map((task) => (
                    <Card key={task.id} task={task} waiting={waitingFor(task, board.tasks)} actions={actions} onOpen={onOpen} />
                  ))}
                </ul>
              </section>
            );
          })}
        </div>
      </div>
    </>
  );
}

function SprintSummary({ sprint, tasks }: { sprint: Sprint; tasks: Task[] }) {
  const { t } = useLocale();
  const dates = useDates();
  const today = isoDay();
  let timing = "";
  if (sprint.start && today < sprint.start) timing = t("scrum.startsIn", { days: daysBetween(today, sprint.start) });
  else if (sprint.end && today > sprint.end) timing = t("scrum.ended");
  else if (sprint.end) timing = t("scrum.daysLeft", { days: daysBetween(today, sprint.end) });

  return (
    <div className="surface-quiet mt-4 flex flex-wrap items-center justify-between gap-x-10 gap-y-4 px-5 py-4">
      <div className="min-w-0 max-w-2xl">
        <p className="text-title">{sprint.goal || sprint.name}</p>
        <p className="mt-1 text-body-sm text-muted-foreground">
          {dates.range(sprint.start, sprint.end)}
          {timing && ` · ${timing}`}
          {sprint.release && ` · ${sprint.release}`}
        </p>
      </div>
      <dl className="flex flex-wrap gap-x-7 gap-y-2">
        {OWNERS.map((owner) => {
          const mine = tasks.filter((task) => task.owners.includes(owner));
          const points = (rows: Task[]) => rows.reduce((sum, task) => sum + task.points, 0);
          return (
            <div key={owner} className="flex items-center gap-2.5">
              <OwnerBadge owner={owner} />
              <div>
                <dt className="text-caption text-muted-foreground">{OWNER_NAME[owner]}</dt>
                <dd className="tabular text-body-sm font-semibold">
                  {t("scrum.load", { done: points(mine.filter((task) => task.status === "done")), total: points(mine) })}
                </dd>
              </div>
            </div>
          );
        })}
      </dl>
    </div>
  );
}

function Card({ task, waiting, actions, onOpen }: { task: Task; waiting: string[]; actions: BoardActions; onOpen: (task: Task) => void }) {
  const { t } = useLocale();
  return (
    <li
      draggable
      onDragStart={(event) => {
        event.dataTransfer.setData("text/plain", task.id);
        event.dataTransfer.effectAllowed = "move";
      }}
      className="cursor-grab rounded-xl border border-border bg-card p-3 shadow-xs transition-shadow duration-fast hover:shadow-md active:cursor-grabbing"
    >
      <button type="button" onClick={() => onOpen(task)} className="block w-full text-left">
        <span className="flex items-center justify-between gap-2 text-caption text-muted-foreground">
          <span className="font-ledger">{task.id}</span>
          {task.points > 0 && <span className="tabular">{t("scrum.points", { points: task.points })}</span>}
        </span>
        <span className="mt-1.5 line-clamp-4 text-body-sm font-medium leading-snug text-foreground">{task.title}</span>
      </button>
      {(task.type === "decision" || waiting.length > 0) && (
        <p className="mt-2 flex flex-wrap items-center gap-1.5">
          {task.type === "decision" && <Pill tone="accent">{t(TYPE_LABEL.decision)}</Pill>}
          {waiting.length > 0 && (
            <span className="inline-flex items-center gap-1 text-caption text-muted-foreground">
              <IconClock className="h-3.5 w-3.5" /> {t("scrum.waitsFor", { ids: waiting.join(", ") })}
            </span>
          )}
        </p>
      )}
      <div className="mt-3 flex items-center justify-between gap-2">
        <span className="flex -space-x-1.5">
          {task.owners.length ? (
            task.owners.map((owner) => <OwnerBadge key={owner} owner={owner} className="ring-2 ring-card" />)
          ) : (
            <span className="text-caption text-muted-foreground">{t("scrum.unassigned")}</span>
          )}
        </span>
        <StatusSelect task={task} onChange={(status) => void actions.saveTask(task.id, { status })} className="w-32" />
      </div>
    </li>
  );
}
