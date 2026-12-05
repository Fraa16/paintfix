/**
 * Stammdaten Fahrzeug (Adresse, Kontakt, Öffnungszeiten). Adresse und Telefon hat PaintFix am
 * 14.10.2026 bestätigt, Rechtsform, Inhaber, Anschrift und „nach Terminvereinbarung“ am 05.12.2026.
 * Steuer: PaintFix ist seit Dezember 2026 regelbesteuert (nicht mehr Kleinunternehmer); alle Preise
 * auf der Website verstehen sich inklusive MwSt. Offen ist nur noch, was in `unconfirmed` steht.
 * Aviation-Kontaktdaten stehen in aviation.json (opsPhone, opsMail).
 *
 * Anschrift: einzige Quelle für Impressum, Footer, Routen-Link, strukturierte Daten und die
 * Aviation-Seiten (content/aviation.ts). PaintFix zieht in nächster Zeit um (Stand 05.12.2026):
 * Bis zum Umzug gilt Orkotten 43, danach hier die neue Anschrift eintragen. Bleibt der Ort nicht
 * Telgte, ändern sich auch Texte, Seitentitel und Share-Bilder (Suche nach „Telgte“) und der
 * Firmensitz auf der Aviation-Karte (seatOnMap in aviation-meta.ts).
 */
const street = "Orkotten 43";
const postalCode = "48291";
const city = "Telgte";

export const site = {
  name: "PaintFix",
  owner: "Arian Hassanzadeh",
  legalForm: "Einzelunternehmen",
  street,
  postalCode,
  city,
  phoneDisplay: "+49 176 60025533",
  phoneHref: "tel:+4917660025533",
  email: "hallo@paintfix.de",
  hoursText: "Nach Terminvereinbarung",
  mapsUrl: `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${street} ${postalCode} ${city}`)}`,
  /** Bis zur Bestätigung durch PaintFix offen. PLATZHALTER: E-Mail kommt mit der Domain. */
  unconfirmed: ["email"] as const,
} as const;

/**
 * Öffnungszeiten je Wochentag (0 = Sonntag) als [öffnet, schließt] in vollen Stunden,
 * Zeitzone Europe/Berlin. Grundlage für den Live-Status (README 9.9).
 * `null`: Termine nur nach Vereinbarung (PaintFix, 05.12.2026). Dann zeigt die Website `hoursText`
 * statt des Live-Status, und die strukturierten Daten nennen keine Öffnungszeiten. Feste Zeiten hier
 * eintragen, dann erscheint der Live-Status wieder.
 */
export const openingHours: ReadonlyArray<readonly [number, number] | null> | null = null;
