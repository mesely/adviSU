"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import RouteFallback from "@/components/layout/RouteFallback";
import BacklogView from "@/components/scrum/BacklogView";
import BoardView from "@/components/scrum/BoardView";
import SprintsView from "@/components/scrum/SprintsView";
import StackView from "@/components/scrum/StackView";
import TaskDialog from "@/components/scrum/TaskDialog";
import { IconAlert } from "@/components/icons";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { EmptyState } from "@/components/ui/kit";
import { useLocale } from "@/contexts/LocaleContext";
import { useBoard } from "@/hooks/board";
import { OWNERS, OWNER_NAME, type Owner, type TaskFields } from "@/lib/board";
import type { TranslationKey } from "@/localization/resources";
import { cn } from "@/lib/utils";

const VIEWS = ["board", "backlog", "sprints", "stack"] as const;
type View = (typeof VIEWS)[number];
const VIEW_LABEL: Record<View, TranslationKey> = {
  board: "scrum.viewBoard",
  backlog: "scrum.viewBacklog",
  sprints: "scrum.viewSprints",
  stack: "scrum.viewStack",
};

const NEW_TASK: TaskFields = {
  title: "",
  description: "",
  done_when: "",
  epic: "",
  type: "iteration",
  status: "todo",
  owners: [],
  points: 1,
  sprint: null,
  depends_on: [],
};

/** /scrum — the team's own workspace: sprints, tasks and what the product is built with. */
export default function ScrumPage() {
  const { t } = useLocale();
  const router = useRouter();
  const requested = useSearchParams().get("view") as View | null;
  const view = requested && VIEWS.includes(requested) ? requested : "board";
  const { board, error, reload, actions } = useBoard();
  const [owner, setOwner] = useState<Owner | null>(null);
  const [query, setQuery] = useState("");
  const [editing, setEditing] = useState<(TaskFields & { id?: string }) | null>(null);

  const openNew = (sprint: string | null) => setEditing({ ...NEW_TASK, sprint, owners: owner ? [owner] : [] });
  const shared = { owner, query, actions, onOpen: setEditing, onNew: openNew };

  let content;
  if (view === "stack") content = <StackView />;
  else if (!board && error)
    content = (
      <EmptyState icon={IconAlert} title={t("scrum.loadFailed")} body={t(error)} action={<Button onClick={() => void reload()}>{t("scrum.retry")}</Button>} />
    );
  else if (!board) content = <RouteFallback />;
  else if (view === "board") content = <BoardView board={board} {...shared} />;
  else if (view === "backlog") content = <BacklogView board={board} {...shared} />;
  else content = <SprintsView board={board} actions={actions} />;

  return (
    <AppShell title={t("scrum.title")} subtitle={t("scrum.subtitle")}>
      <div className="mx-auto w-full max-w-wide px-4 py-5 md:px-6 md:py-7">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-x-6 gap-y-4">
          <nav aria-label={t("scrum.views")} className="flex flex-wrap gap-1 rounded-xl bg-muted p-1">
            {VIEWS.map((name) => (
              <button
                key={name}
                type="button"
                aria-current={view === name ? "page" : undefined}
                onClick={() => router.replace(`/scrum?view=${name}`)}
                className={cn(
                  "h-9 rounded-lg px-3.5 text-body-sm font-semibold transition-colors duration-fast",
                  view === name ? "bg-card text-foreground shadow-xs" : "text-muted-foreground hover:text-foreground",
                )}
              >
                {t(VIEW_LABEL[name])}
              </button>
            ))}
          </nav>
          {(view === "board" || view === "backlog") && (
            <div className="flex flex-wrap items-center gap-2">
              <div role="group" aria-label={t("scrum.filterByOwner")} className="flex gap-1">
                {[null, ...OWNERS].map((name) => (
                  <button
                    key={name ?? "all"}
                    type="button"
                    aria-pressed={owner === name}
                    onClick={() => setOwner(name)}
                    className={cn(
                      "h-9 rounded-full px-3 text-[0.8125rem] font-semibold transition-colors duration-fast",
                      owner === name ? "bg-primary-subtle text-primary-emphasis" : "text-muted-foreground hover:bg-muted hover:text-foreground",
                    )}
                  >
                    {name ? OWNER_NAME[name] : t("scrum.everyone")}
                  </button>
                ))}
              </div>
              <Input type="search" aria-label={t("scrum.search")} placeholder={t("scrum.search")} value={query} onChange={(event) => setQuery(event.target.value)} className="h-9 w-44" />
            </div>
          )}
        </div>
        {content}
      </div>
      {editing && board && <TaskDialog key={editing.id ?? "new"} task={editing} board={board} actions={actions} onClose={() => setEditing(null)} />}
    </AppShell>
  );
}
