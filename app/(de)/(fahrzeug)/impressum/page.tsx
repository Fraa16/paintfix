import type { Metadata } from "next";
import { SectionRule } from "@/components/fahrzeug/design/ui";
import { CarFacts, carContactRows } from "@/components/fahrzeug/Facts";
import { LegalGrid, LegalNote, LegalPage } from "@/components/fahrzeug/legal/LegalPage";
import { site } from "@/content/site";

export const metadata: Metadata = {
  title: "Impressum",
  robots: { index: false, follow: true },
};

/**
 * Impressum: bekannte Angaben aus content/site.ts. Die übrigen Pflichtangaben fehlen noch (README 3)
 * und kommen vor dem Launch dazu.
 */
export default function ImpressumPage() {
  return (
    <LegalPage title="Impressum" lead="Angaben zum Anbieter dieser Website.">
      <LegalGrid>
        <div>
          <SectionRule tone="light" label="Anbieter" />
          <CarFacts
            className="mt-8"
            rows={[
              { label: "Name", value: site.name },
              { label: "Rechtsform", value: site.legalForm },
              { label: "Inhaber", value: site.owner },
              { label: "Anschrift", value: `${site.street}, ${site.postalCode}\u00A0${site.city}` },
              ...carContactRows,
            ]}
          />
        </div>
        <LegalNote title="Noch nicht vollständig">
          <p>
            Die weiteren Pflichtangaben nach §&nbsp;5 DDG und die Angaben zur
            Verbraucherstreitbeilegung ergänzen wir vor dem Start der Website.
          </p>
          <p>Die E-Mail-Adresse folgt mit der neuen Domain.</p>
        </LegalNote>
      </LegalGrid>
    </LegalPage>
  );
}
