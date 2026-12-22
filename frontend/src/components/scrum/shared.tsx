import type { SelectHTMLAttributes } from "react";
import { IconChevronDown } from "@/components/icons";
import { useLocale } from "@/contexts/LocaleContext";
import { OWNERS, OWNER_NAME, STATUSES, STATUS_LABEL, type Owner, type Status, type Task } from "@/lib/board";
import { cn } from "@/lib/utils";

const OWNER_CLS: Record<Owner, string> = {
  selman: "bg-primary text-primary-foreground",
  korhan: "bg-secondary text-secondary-foreground",
  claude: "bg-accent text-accent-foreground",
};

/** Initial on the owner's colour. The name is always available as text to assistive technology. */
export function OwnerBadge({ owner, className }: { owner: Owner; className?: string }) {
  return (
    <span
      title={OWNER_NAME[owner]}
      className={cn("grid h-6 w-6 shrink-0 place-items-center rounded-full text-[0.6875rem] font-bold", OWNER_CLS[owner], className)}
    >
      <span aria-hidden="true">{OWNER_NAME[owner][0]}</span>
      <span className="sr-only">{OWNER_NAME[owner]}</span>
    </span>
  );
}

/** Assign or unassign with one click. Decisions stay with people, so Claude is off for them. */
export function OwnerPicker({
  task,
  onChange,
  labelled = false,
}: {
  task: Pick<Task, "owners" | "type"> & { id?: string };
  onChange: (owners: Owner[]) => void;
  labelled?: boolean;
}) {
  const { t } = useLocale();
  return (
    <span role="group" aria-label={task.id ? t("scrum.ownersOf", { id: task.id }) : t("scrum.owners")} className="inline-flex flex-wrap gap-1.5">
      {OWNERS.map((owner) => {
        const on = task.owners.includes(owner);
        const refused = owner === "claude" && task.type === "decision";
        return (
          <button
            key={owner}
            type="button"
            aria-pressed={on}
            aria-label={OWNER_NAME[owner]}
            disabled={refused && !on}
            title={refused ? t("scrum.errorDecisionOwner") : OWNER_NAME[owner]}
            onClick={() => onChange(on ? task.owners.filter((other) => other !== owner) : [...task.owners, owner])}
            className={cn(
              "inline-flex h-8 items-center justify-center rounded-full border text-[0.75rem] font-semibold transition-colors duration-fast disabled:cursor-not-allowed disabled:opacity-35",
              labelled ? "px-3.5" : "w-8",
              on ? cn("border-transparent", OWNER_CLS[owner]) : "border-dashed border-border-strong text-muted-foreground hover:border-solid hover:text-foreground",
            )}
          >
            {labelled ? OWNER_NAME[owner] : OWNER_NAME[owner][0]}
          </button>
        );
      })}
    </span>
  );
}

export function Select({ className, children, ...props }: SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <span className={cn("relative inline-flex", className)}>
      <select
        {...props}
        className="h-9 w-full cursor-pointer appearance-none truncate rounded-lg border border-border-strong bg-card pl-3 pr-8 text-[0.8125rem] font-medium text-foreground hover:border-primary/40 focus-visible:border-ring focus-visible:ring-4 focus-visible:ring-ring/20"
      >
        {children}
      </select>
      <IconChevronDown className="pointer-events-none absolute right-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
    </span>
  );
}

export function StatusSelect({ task, onChange, className }: { task: Task; onChange: (status: Status) => void; className?: string }) {
  const { t } = useLocale();
  return (
    <Select
      aria-label={t("scrum.statusOf", { id: task.id })}
      value={task.status}
      onChange={(event) => onChange(event.target.value as Status)}
      className={className}
    >
      {STATUSES.map((status) => (
        <option key={status} value={status}>
          {t(STATUS_LABEL[status])}
        </option>
      ))}
    </Select>
  );
}

export function useDates() {
  const { locale, t } = useLocale();
  const format = (day: string) =>
    new Intl.DateTimeFormat(locale === "tr" ? "tr-TR" : "en-GB", { day: "numeric", month: "short", year: "numeric" }).format(
      new Date(`${day}T00:00:00`),
    );
  return {
    format,
    range: (start: string | null, end: string | null) => {
      if (!start && !end) return t("scrum.noDates");
      return `${start ? format(start) : "?"} – ${end ? format(end) : t("scrum.openEnd")}`;
    },
  };
}
