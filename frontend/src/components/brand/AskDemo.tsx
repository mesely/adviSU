import { useEffect, useMemo, useRef, useState } from "react";
import { IconArrowUp } from "@/components/icons";
import { useLocale } from "@/contexts/LocaleContext";
import { usePrefersReducedMotion } from "@/hooks/motion";
import { localizedContent } from "@/localization/resources";

const TYPE_MS = 42;
const DELETE_MS = 18;
const HOLD_MS = 2000;
const REDUCED_MS = 5000;

/** Types one question, holds it, clears it, moves to the next. Reduced motion: swaps whole questions. */
function useTypedQuestion(questions: readonly string[], reduced: boolean) {
  const [index, setIndex] = useState(0);
  const [length, setLength] = useState(0);
  const [deleting, setDeleting] = useState(false);
  const timer = useRef<number | undefined>(undefined);
  const target = questions[index % questions.length] ?? "";

  useEffect(() => {
    const next = () => setIndex((current) => (current + 1) % questions.length);
    if (reduced) {
      timer.current = window.setTimeout(next, REDUCED_MS);
    } else if (!deleting && length >= target.length) {
      timer.current = window.setTimeout(() => setDeleting(true), HOLD_MS);
    } else if (deleting && length === 0) {
      timer.current = window.setTimeout(() => {
        setDeleting(false);
        next();
      }, TYPE_MS);
    } else {
      timer.current = window.setTimeout(
        () => setLength((current) => current + (deleting ? -1 : 1)),
        deleting ? DELETE_MS : TYPE_MS,
      );
    }
    return () => window.clearTimeout(timer.current);
  }, [deleting, index, length, questions, reduced, target]);

  return { text: reduced ? target : target.slice(0, length), index };
}

/**
 * The composer of the chat, asking the questions students bring here. It is a picture of the
 * product, not a control: nothing in it can be used before signing in, so all of it is hidden from
 * assistive technology and one sentence with the questions is read instead.
 */
export default function AskDemo({ className }: { className?: string }) {
  const { locale, t } = useLocale();
  const reduced = usePrefersReducedMotion();
  const questions = useMemo(() => localizedContent.sampleQuestions(locale), [locale]);
  const { text, index } = useTypedQuestion(questions, reduced);
  const upNext = [1, 2].map((step) => questions[(index + step) % questions.length]);

  return (
    <div className={className} data-testid="ask-demo">
      <p className="text-label text-muted-foreground">{t("login.askLabel")}</p>
      <ul className="sr-only">
        {questions.map((question) => (
          <li key={question}>{question}</li>
        ))}
      </ul>
      <div aria-hidden="true">
        <div className="mt-3 flex items-center gap-3 rounded-2xl border border-border bg-card px-4 py-3.5 shadow-lg">
          <p className="flex min-h-[2.75rem] min-w-0 flex-1 items-center text-body leading-snug text-foreground">
            <span>
              {text}
              <span className="ml-[3px] inline-block h-[1.1em] w-[2px] translate-y-[0.2em] bg-accent motion-safe:animate-pulse" />
            </span>
          </p>
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-primary text-primary-foreground">
            <IconArrowUp className="h-4 w-4" />
          </span>
        </div>
        <div className="mt-4 flex items-center gap-1.5">
          {questions.map((question, dot) => (
            <span
              key={question}
              className={`h-[3px] rounded-full transition-all duration-moderate ${dot === index ? "w-6 bg-accent" : "w-2.5 bg-border"}`}
            />
          ))}
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          {upNext.map((question) => (
            <span key={question} className="max-w-full truncate rounded-full border border-border bg-card/70 px-3 py-1.5 text-caption text-muted-foreground">
              {question}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
