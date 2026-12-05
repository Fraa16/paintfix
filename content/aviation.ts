import data from "./aviation.json";
import type { Locale } from "./aviation-meta";
import { site } from "./site";

/**
 * Aviation-Texte DE/EN aus design/handoff/content/aviation.json (Kopie in content/aviation.json).
 * Die Schlüssel sind in README 8.4 beschrieben. Nachweise, Bericht, Flughäfen, Flotte, Vertragsmodelle
 * und Richtwerte sind Platzhalter, bis PaintFix sie bestätigt (README 3).
 */

export type AviationCopy = (typeof data)["de"];

/** footAddr in aviation.json enthält nur den Namen; die Anschrift kommt aus site.ts (eine Quelle). */
const withAddress = (copy: AviationCopy): AviationCopy => ({
  ...copy,
  footAddr: [copy.footAddr[0], site.street, `${site.postalCode} ${site.city}`],
});

export const aviation: Record<Locale, AviationCopy> = {
  de: withAddress(data.de),
  en: withAddress(data.en),
};

export * from "./aviation-meta";
