"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import AppShell, { PageIntro } from "@/components/layout/AppShell";
import { IconAlert, IconSpinner } from "@/components/icons";
import { EmptyState } from "@/components/ui/kit";
import { useLocale } from "@/contexts/LocaleContext";
import { fetchQuestionTree, type QuestionNode } from "@/lib/api";
import { cn } from "@/lib/utils";

/**
 * `/dev/questions`: the question tree of the advising chat. Each main question opens to the right
 * into its follow-ups; a selected question shows what computes it, from which data, and what the
 * model does. The server reads file, function and line from the running code.
 */
export default function QuestionTreePage() {
  const { t } = useLocale();
  const [nodes, setNodes] = useState<QuestionNode[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [selectedId, setSelectedId] = useState<string>(() => window.location.hash.slice(1));

  useEffect(() => {
    fetchQuestionTree().then(setNodes, () => setFailed(true));
  }, []);

  const children = useMemo(() => {
    const map = new Map<string | null, QuestionNode[]>();
    for (const node of nodes ?? []) map.set(node.parent, [...(map.get(node.parent) ?? []), node]);
    return map;
  }, [nodes]);
  const roots = children.get(null) ?? [];
  const selected = nodes?.find((node) => node.id === selectedId) ?? roots[0];

  // A link from an answer ("/dev/questions#gpa.target") lands on its question.
  useEffect(() => {
    if (nodes && window.location.hash) document.getElementById(window.location.hash.slice(1))?.scrollIntoView({ block: "center" });
  }, [nodes]);

  const select = useCallback((id: string) => {
    setSelectedId(id);
    window.history.replaceState(null, "", `#${id}`);
  }, []);

  return (
    <AppShell title={t("tree.title")} subtitle={t("tree.subtitle")}>
      <div className="brand-wash min-h-full">
        <div className="mx-auto max-w-[88rem] px-4 pb-16 pt-7 sm:px-6 sm:pt-10">
          <PageIntro title={t("tree.heroTitle")} body={t("tree.heroBody")} />
          {failed ? (
            <EmptyState icon={IconAlert} title={t("tree.failedTitle")} body={t("tree.failedBody")} />
          ) : !nodes || !selected ? (
            <p role="status" className="flex items-center gap-2 text-muted-foreground">
              <IconSpinner className="h-4 w-4 animate-spin" /> {t("tree.loading")}
            </p>
          ) : (
            <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_23rem]">
              <div className="space-y-6">
                {roots.map((root) => (
                  <section key={root.id} aria-label={t("tree.title")} className="surface p-5 sm:p-6">
                    <div className="grid gap-4 lg:grid-cols-[minmax(0,13rem)_minmax(0,1fr)] lg:items-center lg:gap-0">
                      <NodeButton node={root} depth={0} active={selected.id === root.id} onSelect={select} />
                      <ul>
                        {(children.get(root.id) ?? []).map((branch, index, all) => (
                          <li
                            key={branch.id}
                            className={cn(
                              "relative grid gap-2 py-2 pl-6 lg:grid-cols-2 lg:items-center lg:gap-0 lg:pl-14",
                              // The trunk: a vertical line between the first and the last branch.
                              "before:absolute before:left-2 before:w-px before:bg-border-strong lg:before:left-7",
                              index === 0 ? "before:top-0 lg:before:top-1/2" : "before:top-0",
                              index === all.length - 1 ? "before:bottom-auto before:h-8 lg:before:h-1/2" : "before:bottom-0",
                              // The twig from the trunk to this branch.
                              "after:absolute after:left-2 after:top-8 after:h-px after:w-4 after:bg-border-strong lg:after:left-7 lg:after:top-1/2 lg:after:w-7",
                            )}
                          >
                            {index === 1 && (
                              <span aria-hidden="true" className="absolute left-0 top-1/2 hidden h-px w-7 bg-border-strong lg:block" />
                            )}
                            <NodeButton node={branch} depth={1} active={selected.id === branch.id} onSelect={select} />
                            {(children.get(branch.id) ?? []).map((leaf) => (
                              <div
                                key={leaf.id}
                                className="relative pl-6 before:absolute before:left-0 before:top-1/2 before:h-px before:w-6 before:bg-border-strong lg:pl-10 lg:before:w-10"
                              >
                                <NodeButton node={leaf} depth={2} active={selected.id === leaf.id} onSelect={select} />
                              </div>
                            ))}
                          </li>
                        ))}
                      </ul>
                    </div>
                    {/* Without room for a side panel, the detail opens under the tree it belongs to. */}
                    {selected.id.split(".")[0] === root.id && <NodeDetail node={selected} className="mt-5 border-t border-border pt-5 xl:hidden" />}
                  </section>
                ))}
              </div>
              <NodeDetail node={selected} className="surface hidden p-5 xl:sticky xl:top-6 xl:block" />
            </div>
          )}
          <p className="mt-10 text-body-sm">
            <Link href="/dev" className="font-medium text-primary-emphasis underline-offset-2 hover:underline">{t("tree.backToGuide")}</Link>
          </p>
        </div>
      </div>
    </AppShell>
  );
}

function NodeButton({ node, depth, active, onSelect }: { node: QuestionNode; depth: 0 | 1 | 2; active: boolean; onSelect: (id: string) => void }) {
  const { locale } = useLocale();
  return (
    <button
      type="button"
      id={node.id}
      aria-pressed={active}
      onClick={() => onSelect(node.id)}
      className={cn(
        "w-full scroll-mt-24 rounded-xl border px-4 py-3 text-left leading-snug transition-colors duration-fast",
        depth === 0 ? "text-body font-semibold" : "text-body-sm font-medium",
        active
          ? "border-primary bg-primary text-primary-foreground"
          : depth === 0
            ? "border-primary/30 bg-primary-subtle text-foreground hover:border-primary"
            : "border-border-strong bg-card text-foreground hover:border-primary",
      )}
    >
      {node.question[locale]}
    </button>
  );
}

function NodeDetail({ node, className }: { node: QuestionNode; className?: string }) {
  const { locale, t } = useLocale();
  const ideal = node.ideal_answer[locale];
  return (
    <aside aria-live="polite" aria-label={t("tree.detail")} className={cn("space-y-5", className)}>
      <div>
        <h3 className="text-title text-foreground">{node.question[locale]}</h3>
        <p className="mt-1 text-caption text-muted-foreground">{node.id}</p>
      </div>
      <dl className="space-y-4 text-body-sm">
        <div>
          <dt className="font-semibold text-foreground">{t("tree.computedBy")}</dt>
          <dd className="mt-1 break-all font-ledger text-caption text-muted-foreground">
            {node.engine.file}:{node.engine.line}
            <br />
            {node.engine.function}()
          </dd>
        </div>
        <div>
          <dt className="font-semibold text-foreground">{t("tree.data")}</dt>
          <dd className="mt-1">
            <ul className="space-y-0.5 font-ledger text-caption text-muted-foreground">
              {node.sources.map((source) => <li key={source} className="break-all">{source}</li>)}
            </ul>
          </dd>
        </div>
        <div>
          <dt className="font-semibold text-foreground">{t("tree.model")}</dt>
          <dd className="mt-1 text-muted-foreground">{t(node.model_role === "lead" ? "tree.modelLead" : "tree.modelNone")}</dd>
        </div>
        <div>
          <dt className="font-semibold text-foreground">{t("tree.ideal")}</dt>
          <dd className="mt-1 whitespace-pre-line text-muted-foreground">{ideal || t("tree.idealPending")}</dd>
        </div>
      </dl>
    </aside>
  );
}
