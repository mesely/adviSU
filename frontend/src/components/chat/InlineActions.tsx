import { useEffect, useMemo, useState } from "react";
import { IconCheck, IconPaperclip, IconSpinner } from "@/components/icons";
import { useLocale } from "@/contexts/LocaleContext";
import { TranscriptCancelled, useTranscriptImport } from "@/contexts/TranscriptImportContext";
import { getCurricula, getProfile, saveProfile, type CurriculumRow } from "@/lib/api";
import { programDisplayName, termDisplayLabel } from "@/localization/resources";
import { cn } from "@/lib/utils";

/**
 * Small, deterministic actions that appear inside an answer when the server needs something from
 * the student before it can answer: the program and entry term, or the course history. Both use
 * the same endpoints as the Profile and Courses pages and then ask the original question again,
 * so the student never has to leave the chat or retype anything.
 */

const optionClass =
  "flex min-h-[2.75rem] items-center justify-center rounded-xl border border-border bg-background px-3 py-2 text-body-sm font-medium text-foreground transition-[border-color,background-color,transform] duration-fast ease-standard hover:border-primary/50 hover:bg-primary-subtle active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-50";

export function ProfileSetupCard({ username, onDone, entryTerm }: { username: string; onDone: () => void; entryTerm?: { major: string; curriculum_term: string } | null }) {
  const { locale, t } = useLocale();
  const importTranscript = useTranscriptImport();
  const [rows, setRows] = useState<CurriculumRow[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [program, setProgram] = useState<string | null>(entryTerm?.major ?? null);
  const [state, setState] = useState<"idle" | "saving" | "saved" | "error">("idle");
  /** Term read from the transcript but not certain: offered first, never saved silently. */
  const [suggested, setSuggested] = useState<string | null>(entryTerm?.curriculum_term ?? null);
  const [reading, setReading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  /** The transcript answers both questions at once; only an uncertain entry term is asked. */
  async function attach(file: File) {
    setReading(true);
    setUploadError(null);
    try {
      const result = await importTranscript(username, file);
      const profile = await getProfile(username);
      if (profile.major && profile.curriculum_term) {
        setState("saved");
        onDone();
        return;
      }
      setSuggested(result.entry_term?.curriculum_term ?? null);
      if (profile.major) setProgram(profile.major);
    } catch (err) {
      if (!(err instanceof TranscriptCancelled)) setUploadError(err instanceof Error ? err.message : "");
    } finally {
      setReading(false);
    }
  }

  useEffect(() => {
    let cancelled = false;
    getCurricula()
      .then((data) => !cancelled && setRows(data.majors))
      .catch(() => !cancelled && setFailed(true));
    return () => {
      cancelled = true;
    };
  }, []);

  const programs = useMemo(() => {
    const byCode = new Map<string, string>();
    for (const row of rows ?? []) if (!byCode.has(row.program)) byCode.set(row.program, row.program_name);
    return [...byCode.entries()]
      .map(([code, name]) => ({ code, name: programDisplayName(locale, code, name) }))
      .sort((a, b) => a.name.localeCompare(b.name, locale));
  }, [rows, locale]);
  const terms = useMemo(
    () => (rows ?? []).filter((row) => row.program === program).sort((a, b) => b.curriculum_term.localeCompare(a.curriculum_term)),
    [rows, program],
  );

  async function choose(row: CurriculumRow) {
    setState("saving");
    try {
      await saveProfile(username, { major: row.program, degree_code: row.degree_code, curriculum_term: row.curriculum_term });
      setState("saved");
      onDone();
    } catch {
      setState("error");
    }
  }

  if (failed) return <p className="mt-3 text-body-sm text-muted-foreground">{t("onboarding.loadFailed")}</p>;
  if (state === "saved") {
    return (
      <p className="mt-3 flex items-center gap-2 text-body-sm text-secondary-emphasis">
        <IconCheck className="h-4 w-4" strokeWidth={2.5} /> {t(entryTerm ? "onboarding.saved" : "inline.profileSaved")}
      </p>
    );
  }
  return (
    <div className="mt-4 rounded-xl border border-border bg-muted/40 p-3 sm:p-4">
      {!rows ? (
        <p className="flex items-center gap-2 text-body-sm text-muted-foreground">
          <IconSpinner className="h-4 w-4 animate-spin" /> {t("common.loading")}
        </p>
      ) : !program ? (
        <>
          <TranscriptButton reading={reading} onFile={(file) => void attach(file)} label={t("inline.fillFromTranscript")} />
          {uploadError !== null && <p className="mt-2 text-body-sm text-destructive">{t("onboarding.transcriptFailed", { message: uploadError })}</p>}
          <p className="mb-2.5 mt-4 text-body-sm font-semibold text-foreground">{t("inline.orChooseProgram")}</p>
          <div className="grid gap-2 sm:grid-cols-2">
            {programs.map(({ code, name }) => (
              <button key={code} type="button" className={cn(optionClass, "justify-start gap-2.5 text-left")} onClick={() => setProgram(code)}>
                <span className="text-[0.72rem] font-semibold text-primary-emphasis">{code}</span>
                <span className="line-clamp-2 leading-snug">{name}</span>
              </button>
            ))}
          </div>
        </>
      ) : (
        <>
          <div className="mb-2.5 flex items-center justify-between gap-2">
            <p className="text-body-sm font-semibold text-foreground">{t(suggested ? "inline.confirmTerm" : "onboarding.askTerm")}</p>
            <button type="button" onClick={() => setProgram(null)} className="rounded-md px-2 py-1 text-caption font-medium text-muted-foreground hover:bg-muted hover:text-foreground">
              {t("inline.changeProgram")}
            </button>
          </div>
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
            {terms.map((row) => (
              <button key={row.curriculum_term} type="button" disabled={state === "saving"} className={cn(optionClass, "whitespace-nowrap tabular", row.curriculum_term === suggested && "border-primary bg-primary-subtle font-semibold")} onClick={() => void choose(row)}>
                {termDisplayLabel(locale, row.admit_term_label || row.curriculum_term)}
              </button>
            ))}
          </div>
          {state === "error" && <p className="mt-2 text-body-sm text-destructive">{t("onboarding.saveFailed")}</p>}
        </>
      )}
    </div>
  );
}

function TranscriptButton({ reading, onFile, label }: { reading: boolean; onFile: (file: File) => void; label: string }) {
  const { t } = useLocale();
  return (
    <label
      className={cn(
        "flex min-h-[3rem] w-full cursor-pointer items-center justify-center gap-2.5 rounded-xl bg-primary px-4 py-2.5 text-body-sm font-semibold text-primary-foreground shadow-sm transition-[background-color,transform] duration-fast hover:bg-blue-600 active:scale-[0.99] focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2",
        reading && "pointer-events-none opacity-80",
      )}
    >
      {reading ? <IconSpinner className="h-4 w-4 animate-spin" /> : <IconPaperclip className="h-4 w-4" />}
      {reading ? t("onboarding.reading") : label}
      <input
        type="file"
        accept="application/pdf,.pdf"
        className="sr-only"
        disabled={reading}
        onChange={(event) => {
          const file = event.target.files?.[0];
          event.target.value = "";
          if (file) onFile(file);
        }}
      />
    </label>
  );
}

export function CourseHistoryCard({ username, onDone }: { username: string; onDone: () => void }) {
  const { t } = useLocale();
  const importTranscript = useTranscriptImport();
  const [state, setState] = useState<
    { kind: "idle" } | { kind: "reading"; name: string } | { kind: "done"; count: number } | { kind: "error"; message: string }
  >({ kind: "idle" });

  async function attach(file: File) {
    setState({ kind: "reading", name: file.name });
    try {
      const result = await importTranscript(username, file);
      setState({ kind: "done", count: result.matched_course_codes.length });
      onDone();
    } catch (err) {
      if (err instanceof TranscriptCancelled) setState({ kind: "idle" });
      else setState({ kind: "error", message: err instanceof Error ? err.message : "" });
    }
  }

  if (state.kind === "done") {
    return (
      <p className="mt-3 flex items-center gap-2 text-body-sm text-secondary-emphasis">
        <IconCheck className="h-4 w-4" strokeWidth={2.5} /> {t("onboarding.transcriptDone", { count: state.count })}
      </p>
    );
  }
  return (
    <div className="mt-4 rounded-xl border border-border bg-muted/40 p-3 sm:p-4">
      <TranscriptButton reading={state.kind === "reading"} onFile={(file) => void attach(file)} label={t("inline.uploadTranscript")} />
      <p className="mt-2.5 text-center text-caption text-muted-foreground">{t("inline.pasteHint")}</p>
      {state.kind === "error" && <p className="mt-2 text-body-sm text-destructive">{t("onboarding.transcriptFailed", { message: state.message })}</p>}
    </div>
  );
}
