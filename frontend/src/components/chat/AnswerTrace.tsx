import { IconFileCode } from "@/components/icons";
import { useLocale } from "@/contexts/LocaleContext";
import type { AnswerTraceData } from "@/lib/api";
import type { TranslationKey } from "@/localization/resources";

const MODEL_ROLE: Record<AnswerTraceData["model"]["role"], TranslationKey> = {
  none: "trace.modelNone",
  lead: "trace.modelLead",
  lead_rejected: "trace.modelLeadRejected",
  lead_unavailable: "trace.modelLeadUnavailable",
  answer: "trace.modelAnswer",
};

/**
 * What produced this answer: code, data and the model's share. The server sends it to developer
 * accounts only, so students never see it.
 */
export default function AnswerTrace({ trace }: { trace: AnswerTraceData }) {
  const { locale, t } = useLocale();
  return (
    <details className="group mt-4 rounded-xl border border-border bg-muted/40 text-body-sm">
      <summary className="flex cursor-pointer items-center gap-2 px-4 py-2.5 font-medium text-muted-foreground hover:text-foreground">
        <IconFileCode className="h-4 w-4 shrink-0" />
        {t("trace.title")}
      </summary>
      <div className="space-y-4 border-t border-border px-4 py-4">
        {trace.node && (
          <p>
            <span className="text-muted-foreground">{t("trace.node")}: </span>
            <a href={`/dev/questions#${trace.node}`} className="font-medium text-primary-emphasis underline-offset-2 hover:underline">
              {trace.node}
            </a>
          </p>
        )}
        <section>
          <h4 className="font-semibold text-foreground">{t("trace.steps")}</h4>
          {trace.steps.length === 0 ? (
            <p className="mt-1 text-muted-foreground">{t("trace.noSteps")}</p>
          ) : (
            <ol className="mt-1.5 space-y-2">
              {trace.steps.map((step) => (
                <li key={`${step.file}:${step.function}`}>
                  <span className="block text-foreground">{step.label[locale]}</span>
                  <code className="block break-all font-ledger text-caption text-muted-foreground">
                    {step.file}:{step.line} · {step.function}()
                    {step.count > 1 && ` · ${step.count}×`}
                  </code>
                </li>
              ))}
            </ol>
          )}
        </section>
        <section>
          <h4 className="font-semibold text-foreground">{t("trace.model")}</h4>
          <p className="mt-1 text-muted-foreground">{t(MODEL_ROLE[trace.model.role], { model: trace.model.label })}</p>
        </section>
        {trace.sources.length > 0 && (
          <section>
            <h4 className="font-semibold text-foreground">{t("trace.sources")}</h4>
            <ul className="mt-1 space-y-0.5">
              {trace.sources.map((source) => (
                <li key={source} className="break-all font-ledger text-caption text-muted-foreground">{source}</li>
              ))}
            </ul>
          </section>
        )}
      </div>
    </details>
  );
}
