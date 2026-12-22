"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { IconAlert, IconCircleCheck, IconClose, IconSpinner, IconTrash } from "@/components/icons";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useLocale } from "@/contexts/LocaleContext";
import { ALL_GRADES, type ScannedCourse, type TranscriptDraft } from "@/lib/api";
import type { PicturePage } from "@/lib/transcript-picture";
import { cn } from "@/lib/utils";

export type ScanState =
  | { kind: "reading"; done: number; total: number }
  | { kind: "review"; draft: TranscriptDraft; pages: PicturePage[] };

interface Props {
  scan: ScanState;
  onCancel: () => void;
  /** Rejects when saving fails; the dialog stays open so no correction is lost. */
  onSave: (courses: { code: string; grade: string }[]) => Promise<void>;
}

const CODE = /^[A-Z]{2,6} \d{3,5}[A-Z]{0,2}$/;
const POINTS: Record<string, number> = {
  A: 4, "A-": 3.7, "B+": 3.3, B: 3, "B-": 2.7, "C+": 2.3, C: 2, "C-": 1.7, "D+": 1.3, D: 1, F: 0,
};

type Row = ScannedCourse & { id: number };

/** Only for the comparison with the average printed in the document; the server computes the saved one. */
function average(rows: Row[]): number | null {
  const graded = rows.filter((row) => row.grade in POINTS && row.su_credits > 0);
  const credits = graded.reduce((sum, row) => sum + row.su_credits, 0);
  const points = graded.reduce((sum, row) => sum + POINTS[row.grade] * row.su_credits, 0);
  return credits ? Math.round((points / credits) * 100 + 1e-6) / 100 : null;
}

/** "cs201" -> "CS 201" */
function tidyCode(value: string): string {
  return value.toUpperCase().replace(/\s+/g, " ").replace(/^([A-Z]+)(\d)/, "$1 $2").trimStart();
}

/** The part of the page a row was read from, so the student compares without opening the PDF. */
function LinePicture({ row, page }: { row: Row; page: PicturePage | undefined }) {
  const { t } = useLocale();
  const strip = useRef<HTMLDivElement>(null);
  const gradeFirst = !row.checks.includes("code");
  // On a phone the row is wider than the screen: show its right end, where the grade is.
  useEffect(() => {
    if (strip.current && gradeFirst) strip.current.scrollLeft = strip.current.scrollWidth;
  }, [gradeFirst]);
  const lines = page?.lines.slice(row.first_line, row.last_line + 1) ?? [];
  if (!page?.image || !lines.length) return null;
  const pad = 8;
  const x0 = Math.max(0, Math.min(...lines.map((line) => line.box.x0)) - pad);
  const y0 = Math.max(0, Math.min(...lines.map((line) => line.box.y0)) - pad);
  const width = Math.min(page.width, Math.max(...lines.map((line) => line.box.x1)) + pad) - x0;
  const height = Math.min(page.height, Math.max(...lines.map((line) => line.box.y1)) + pad) - y0;
  return (
    <div ref={strip} className="overflow-x-auto rounded-lg border border-border bg-white">
      <svg viewBox={`${x0} ${y0} ${width} ${height}`} className="block w-full min-w-[34rem]" role="img" aria-label={t("scan.lineOf", { code: row.code })}>
        <image href={page.image} width={page.width} height={page.height} />
      </svg>
    </div>
  );
}

function CourseRow({ row, page, onChange, onRemove }: { row: Row; page: PicturePage | undefined; onChange: (change: Partial<Row>) => void; onRemove: () => void }) {
  const { t } = useLocale();
  const hint = row.checks.length === 2 ? "scan.checkBoth" : row.checks[0] === "code" ? "scan.checkCode" : row.checks[0] === "grade" ? "scan.checkGrade" : null;
  return (
    <li className="space-y-2 py-3">
      <LinePicture row={row} page={page} />
      <div className="flex flex-wrap items-center gap-2">
        <Input
          aria-label={t("scan.codeOf", { code: row.code })}
          value={row.code}
          onChange={(event) => onChange({ code: tidyCode(event.target.value) })}
          aria-invalid={!CODE.test(row.code)}
          className={cn("h-11 w-32 font-semibold", !CODE.test(row.code) && "border-destructive")}
        />
        <select
          aria-label={t("scan.gradeOf", { code: row.code })}
          value={row.grade}
          onChange={(event) => onChange({ grade: event.target.value })}
          aria-invalid={!row.grade}
          className={cn("h-11 w-20 rounded-lg border border-input bg-background px-2 text-base font-semibold", !row.grade && "border-destructive")}
        >
          <option value="" disabled>
            {t("scan.chooseGrade")}
          </option>
          {ALL_GRADES.map((grade) => (
            <option key={grade}>{grade}</option>
          ))}
        </select>
        <span className="min-w-0 flex-1 basis-40 text-body-sm text-muted-foreground">
          {row.title}
          {hint && <span className="block font-medium text-accent-emphasis">{t(hint)}</span>}
        </span>
        <button type="button" onClick={onRemove} aria-label={t("scan.remove", { code: row.code })} className="util-btn h-11 w-11">
          <IconTrash className="h-4 w-4" />
        </button>
      </div>
    </li>
  );
}

function Review({ draft, pages, onCancel, onSave }: { draft: TranscriptDraft; pages: PicturePage[] } & Pick<Props, "onCancel" | "onSave">) {
  const { locale, t } = useLocale();
  const [rows, setRows] = useState<Row[]>(() => draft.courses.map((course, id) => ({ ...course, id })));
  const [saving, setSaving] = useState(false);
  const [failed, setFailed] = useState(false);
  const gpa = useMemo(() => average(rows), [rows]);
  const unfinished = rows.filter((row) => !row.grade || !CODE.test(row.code)).length;
  const number = (value: number | null) => (value === null ? "—" : value.toLocaleString(locale, { minimumFractionDigits: 2 }));
  const matches = gpa !== null && draft.reported_gpa !== null && Math.abs(gpa - draft.reported_gpa) < 0.006;

  async function save() {
    setSaving(true);
    setFailed(false);
    try {
      await onSave(rows.map(({ code, grade }) => ({ code, grade })));
    } catch {
      setFailed(true);
      setSaving(false);
    }
  }

  const section = (title: string, list: Row[]) =>
    list.length > 0 && (
      <section className="mt-5">
        <h3 className="text-body-sm font-semibold">{title}</h3>
        <ul className="divide-y divide-border">
          {list.map((row) => (
            <CourseRow
              key={row.id}
              row={row}
              page={pages[row.page]}
              onChange={(change) => setRows((all) => all.map((other) => (other.id === row.id ? { ...other, ...change } : other)))}
              onRemove={() => setRows((all) => all.filter((other) => other.id !== row.id))}
            />
          ))}
        </ul>
      </section>
    );
  const marked = rows.filter((row) => row.checks.length > 0);

  return (
    <>
      <div className="min-h-0 flex-1 overflow-y-auto px-5 pb-4 sm:px-6">
        <p className="text-body-sm text-muted-foreground">{t("scan.reviewBody")}</p>
        <p role="status" className={cn("mt-3 flex gap-2 rounded-xl border border-border px-3 py-2.5 text-body-sm", matches ? "bg-secondary-subtle" : "bg-accent-subtle")}>
          {matches ? <IconCircleCheck className="mt-0.5 h-4 w-4 shrink-0" /> : <IconAlert className="mt-0.5 h-4 w-4 shrink-0" />}
          {t(matches ? "scan.gpaMatches" : draft.reported_gpa === null ? "scan.gpaUnknown" : "scan.gpaDiffers", {
            gpa: number(gpa),
            reported: number(draft.reported_gpa),
          })}
        </p>
        {section(t("scan.toCheck", { count: marked.length }), marked)}
        {section(t(marked.length ? "scan.others" : "scan.all", { count: rows.length - marked.length }), rows.filter((row) => row.checks.length === 0))}
      </div>
      <div className="border-t border-border px-5 py-4 sm:px-6">
        {(failed || unfinished > 0) && (
          <p role="alert" className="mb-3 text-body-sm text-destructive-emphasis">
            {failed ? t("scan.saveFailed") : t("scan.unfinished", { count: unfinished })}
          </p>
        )}
        <div className="flex justify-end gap-2">
          <Button type="button" variant="outline" onClick={onCancel} disabled={saving}>
            {t("scan.close")}
          </Button>
          <Button type="button" onClick={() => void save()} disabled={saving || unfinished > 0 || rows.length === 0}>
            {saving ? t("scan.saving") : t("scan.save", { count: rows.length })}
          </Button>
        </div>
      </div>
    </>
  );
}

export default function ScanReview({ scan, onCancel, onSave }: Props) {
  const { t } = useLocale();
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const element = dialog.current!;
    element.showModal();
    return () => element.close();
  }, []);

  return (
    <dialog
      ref={dialog}
      aria-labelledby="scan-title"
      onClose={() => !dialog.current?.open && onCancel()}
      className="m-auto w-[min(54rem,calc(100vw-1rem))] overflow-hidden rounded-3xl border border-border bg-card p-0 text-card-foreground shadow-xl backdrop:bg-black/50"
    >
      <div className="flex max-h-[92dvh] flex-col">
        <div className="flex items-center justify-between gap-4 px-5 pb-3 pt-5 sm:px-6">
          <h2 id="scan-title" className="text-title-lg">
            {t(scan.kind === "reading" ? "scan.readingTitle" : "scan.reviewTitle")}
          </h2>
          <button type="button" onClick={onCancel} aria-label={t("scan.close")} className="util-btn w-9">
            <IconClose className="h-4 w-4" />
          </button>
        </div>
        {scan.kind === "reading" ? (
          <div className="px-5 pb-6 sm:px-6">
            <p className="text-body-sm text-muted-foreground">{t("scan.readingBody")}</p>
            <progress className="mt-4 h-2 w-full accent-primary" max={scan.total || 1} value={scan.total ? scan.done : undefined} aria-labelledby="scan-title" />
            <p role="status" className="mt-2 flex items-center gap-2 text-body-sm">
              <IconSpinner className="h-4 w-4 animate-spin" />
              {scan.total ? t("scan.progress", { done: scan.done, total: scan.total }) : t("common.loading")}
            </p>
          </div>
        ) : (
          <Review draft={scan.draft} pages={scan.pages} onCancel={onCancel} onSave={onSave} />
        )}
      </div>
    </dialog>
  );
}
