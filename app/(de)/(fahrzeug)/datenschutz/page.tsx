import type { Metadata } from "next";
import { Mono } from "@/components/fahrzeug/design/ui";
import { LegalPage } from "@/components/fahrzeug/legal/LegalPage";
import {
  privacyLead,
  privacySections,
  privacyUpdated,
  type PrivacyBlock,
} from "@/content/datenschutz";

export const metadata: Metadata = {
  title: "Datenschutz",
  robots: { index: false, follow: true },
};

function Block({ block }: { block: PrivacyBlock }) {
  if (typeof block === "string") return <p>{block}</p>;
  return (
    <ul className="flex list-disc flex-col gap-2 pl-5 marker:text-car-muted">
      {block.list.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

/** Datenschutzerklärung aus content/datenschutz.ts (Entwurf bis zur Prüfung, siehe dort). */
export default function DatenschutzPage() {
  return (
    <LegalPage title="Datenschutz" lead={privacyLead}>
      <div className="grid items-start gap-x-[clamp(40px,6vw,96px)] gap-y-12 wide:grid-cols-[240px_minmax(0,720px)]">
        <nav
          aria-label="Abschnitte"
          className="wide:sticky wide:top-[calc(var(--pf-header-h,0px)+32px)]"
        >
          <p className="border-t border-car-ink pt-4 text-car-muted">
            <Mono>Inhalt</Mono>
          </p>
          <ol className="mt-5 flex flex-col gap-2.5 text-[15px] leading-[1.4]">
            {privacySections.map((s) => (
              <li key={s.id}>
                <a href={`#${s.id}`} className="text-car-text transition-colors hover:text-car-red">
                  {s.title}
                </a>
              </li>
            ))}
          </ol>
          <p className="mt-8 text-car-muted">
            <Mono>Stand {privacyUpdated}</Mono>
          </p>
        </nav>
        <div className="flex flex-col gap-14">
          {privacySections.map((s) => (
            <section key={s.id} id={s.id} aria-labelledby={`${s.id}-titel`}>
              <h2
                id={`${s.id}-titel`}
                className="border-t border-car-line pt-5 text-[clamp(22px,2.2vw,28px)] leading-[1.2] font-semibold text-car-ink"
              >
                {s.title}
              </h2>
              <div className="mt-5 flex flex-col gap-4 text-base leading-[1.65] text-pretty text-car-text">
                {s.body.map((b, i) => (
                  <Block key={i} block={b} />
                ))}
              </div>
            </section>
          ))}
        </div>
      </div>
    </LegalPage>
  );
}
