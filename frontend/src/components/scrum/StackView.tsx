import Link from "next/link";
import { IconArrowDown, IconArrowRight, IconExternal } from "@/components/icons";
import { Pill } from "@/components/ui/kit";
import { useLocale } from "@/contexts/LocaleContext";
import { LAYERS, METHOD_GROUPS, TECH_GROUPS, type MethodStatus } from "@/data/techStack";
import type { TranslationKey } from "@/localization/resources";

const STATUS: Record<MethodStatus, { label: TranslationKey; tone: "success" | "neutral" | "accent" }> = {
  used: { label: "scrum.methodUsed", tone: "success" },
  tested: { label: "scrum.methodTested", tone: "neutral" },
  planned: { label: "scrum.methodPlanned", tone: "accent" },
};

/** What the product is built with: architecture, languages, technologies and methods. */
export default function StackView() {
  const { locale, t } = useLocale();
  return (
    <div className="space-y-12">
      <section aria-labelledby="stack-architecture">
        <h2 id="stack-architecture" className="text-headline">
          {t("scrum.architecture")}
        </h2>
        <p className="mt-2 max-w-prose text-body text-muted-foreground">{t("scrum.architectureIntro")}</p>
        <ol className="mt-6 max-w-3xl">
          {LAYERS.map((layer, index) => (
            <li key={layer.where}>
              {index > 0 && <IconArrowDown className="my-1.5 ml-5 h-4 w-4 text-muted-foreground" />}
              <div className="surface-quiet px-5 py-4">
                <h3 className="text-title">{layer.title[locale]}</h3>
                <p className="mt-1 text-body-sm">{layer.body[locale]}</p>
                <Where path={layer.where} />
              </div>
            </li>
          ))}
        </ol>
        <Link href="/dev" className="group mt-5 inline-flex items-center gap-1.5 text-body-sm font-semibold text-primary-emphasis hover:underline">
          {t("scrum.pipelineLink")} <IconArrowRight className="h-4 w-4" />
        </Link>
      </section>

      <section aria-labelledby="stack-technologies">
        <h2 id="stack-technologies" className="text-headline">
          {t("scrum.technologies")}
        </h2>
        <div className="mt-5 space-y-7">
          {TECH_GROUPS.map((group) => (
            <div key={group.id}>
              <h3 className="mb-2.5 text-title">{group.title[locale]}</h3>
              <ul className="surface-quiet divide-y divide-border">
                {group.items.map((item) => (
                  <Row key={item.name} name={item.name} text={item.use[locale]} where={item.where} learn={item.learn} />
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      <section aria-labelledby="stack-methods">
        <h2 id="stack-methods" className="text-headline">
          {t("scrum.methods")}
        </h2>
        <div className="mt-5 space-y-7">
          {METHOD_GROUPS.map((group) => (
            <div key={group.id}>
              <h3 className="mb-2.5 text-title">{group.title[locale]}</h3>
              <ul className="surface-quiet divide-y divide-border">
                {group.items.map((item) => (
                  <Row key={item.name.en} name={item.name[locale]} text={item.what[locale]} where={item.where} learn={item.learn} status={item.status} />
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function Where({ path }: { path: string }) {
  return <code className="mt-1.5 block break-all font-ledger text-caption text-muted-foreground">{path}</code>;
}

function Row({ name, text, where, learn, status }: { name: string; text: string; where?: string; learn: string; status?: MethodStatus }) {
  const { t } = useLocale();
  return (
    <li className="grid gap-x-6 gap-y-1.5 px-5 py-4 md:grid-cols-[15rem_1fr_auto] md:items-start">
      <div className="flex flex-wrap items-center gap-2">
        <span className="text-body-sm font-semibold">{name}</span>
        {status && <Pill tone={STATUS[status].tone}>{t(STATUS[status].label)}</Pill>}
      </div>
      <div>
        <p className="text-body-sm">{text}</p>
        {where && <Where path={where} />}
      </div>
      <a
        href={learn}
        target="_blank"
        rel="noreferrer"
        aria-label={t("scrum.learnAbout", { name })}
        className="inline-flex items-center gap-1 text-body-sm font-semibold text-primary-emphasis hover:underline"
      >
        {t("scrum.learn")} <IconExternal className="h-3.5 w-3.5" />
      </a>
    </li>
  );
}
