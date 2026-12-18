import { site } from "./site";

/**
 * Datenschutzerklärung (Seite /datenschutz, gilt auch für Aviation). Entwurf von Chatifa vom
 * 12.12.2026 auf Grundlage dessen, was die Website tatsächlich tut (Stand des Codes):
 *
 * - Hosting bei Vercel (Funktionen in Frankfurt, vercel.json), Server-Logs
 * - Vercel Web Analytics ohne Cookies (app/(de)/layout.tsx, nur bei VERCEL=1)
 * - drei Formulare (lib/forms/actions.ts): Fahrzeug-Anfrage, Aviation-Angebot, Lieferantenunterlagen;
 *   Versand über Resend, Bestätigungsmail an den Absender bei den ersten beiden
 * - Spam-Schutz ohne Drittanbieter (Honeypot, Ausfüllzeit), sessionStorage nur für den Markenwechsel
 * - Schriften selbst gehostet, keine eingebetteten Karten, Videos oder Social-Media-Inhalte; die
 *   Content Security Policy (next.config.ts) sperrt fremde Quellen
 *
 * PLATZHALTER bis zur Prüfung: Vor dem Launch von einer Fachperson prüfen lassen (keine
 * Rechtsberatung). Bei jeder neuen Funktion, die Daten verarbeitet (Karte, Buchungstool, Chat,
 * Newsletter, Social-Media-Einbindung), diese Datei anpassen. Ungeprüft: ob Vercel und Resend nach
 * dem EU-US Data Privacy Framework zertifiziert sind und wie lange Vercel Logs aufbewahrt. Beim
 * Einrichten von Resend: Region der Domain (EU, Irland, falls angeboten) und den
 * Auftragsverarbeitungsvertrag (DPA) beider Anbieter abschließen bzw. akzeptieren.
 */

export type PrivacyBlock = string | { list: readonly string[] };

export interface PrivacySection {
  id: string;
  title: string;
  body: readonly PrivacyBlock[];
}

export const privacyUpdated = "Dezember 2026";

export const privacyLead =
  "Welche Daten beim Besuch dieser Website und bei einer Anfrage anfallen, wofür wir sie nutzen und welche Rechte Sie haben.";

const address = `${site.street}, ${site.postalCode}\u00A0${site.city}`;

export const privacySections: readonly PrivacySection[] = [
  {
    id: "verantwortlich",
    title: "Verantwortlich",
    body: [
      `Verantwortlich für die Datenverarbeitung auf dieser Website, auch für den Bereich PaintFix Aviation, ist ${site.name}, Inhaber ${site.owner}, ${address}. Sie erreichen uns telefonisch unter ${site.phoneDisplay.replaceAll(" ", "\u00A0")} oder über die Kontaktdaten im Impressum.`,
      "Einen Datenschutzbeauftragten müssen wir nicht benennen. Bei Fragen zum Datenschutz wenden Sie sich direkt an uns.",
    ],
  },
  {
    id: "ueberblick",
    title: "Kurz gesagt",
    body: [
      {
        list: [
          "Diese Website setzt keine Cookies und verfolgt Sie nicht über andere Websites hinweg.",
          "Schriften, Bilder und Skripte kommen von unserem eigenen Server. Wir binden keine Karten, Videos, Social-Media-Inhalte oder Werbung anderer Anbieter ein.",
          "Personenbezogene Daten verarbeiten wir nur, um die Website auszuliefern, ihre Nutzung anonym zu zählen und Ihre Anfrage zu beantworten.",
          "Wir verkaufen keine Daten und geben sie nicht für Werbezwecke weiter.",
        ],
      },
    ],
  },
  {
    id: "hosting",
    title: "Hosting und Server-Logs",
    body: [
      "Die Website liegt bei Vercel Inc. (USA). Die Server, die Ihre Anfragen bearbeiten, stehen in Frankfurt am Main. Beim Aufruf jeder Seite verarbeitet Vercel technisch notwendige Daten: IP-Adresse, Datum und Uhrzeit, aufgerufene Adresse, Browser und Betriebssystem sowie die zuvor besuchte Seite, soweit Ihr Browser sie übermittelt.",
      "Diese Daten brauchen wir, um die Seiten auszuliefern, Fehler zu finden und Angriffe abzuwehren. Rechtsgrundlage ist unser berechtigtes Interesse an einem sicheren und stabilen Betrieb (Art. 6 Abs. 1 lit. f DSGVO). Vercel speichert die Logs nur für kurze Zeit und löscht sie danach automatisch.",
      "Mit Vercel besteht ein Vertrag zur Auftragsverarbeitung (Art. 28 DSGVO). Da Vercel ein Unternehmen in den USA ist, kann ein Zugriff aus den USA nicht ausgeschlossen werden. Die Übermittlung stützt sich auf den Angemessenheitsbeschluss der EU-Kommission zum EU-US Data Privacy Framework, soweit Vercel danach zertifiziert ist, und ergänzend auf die Standardvertragsklauseln der EU-Kommission.",
    ],
  },
  {
    id: "analytics",
    title: "Reichweitenmessung",
    body: [
      "Um zu sehen, welche Seiten gelesen werden und woher Besucher kommen, nutzen wir Vercel Web Analytics. Das Messskript wird von unserer eigenen Domain geladen und kommt ohne Cookies aus. Es legt nichts auf Ihrem Gerät ab und liest nichts aus.",
      "Erfasst werden die aufgerufene Seite, die verweisende Seite, Land, Browser, Betriebssystem und Gerätetyp. Um Aufrufe innerhalb eines Tages zusammenzufassen, bildet Vercel aus den Daten der Anfrage einen Hashwert, der nach 24 Stunden verfällt. Ihre IP-Adresse wird dafür nicht gespeichert. Wir sehen nur zusammengefasste Zahlen, keine einzelnen Personen.",
      "Rechtsgrundlage ist unser berechtigtes Interesse, die Website zu verbessern und zu erfahren, welche Angebote gefragt sind (Art. 6 Abs. 1 lit. f DSGVO). Sie können widersprechen, zum Beispiel indem Sie in Ihrem Browser Tracking-Schutz oder einen Inhaltsblocker aktivieren.",
    ],
  },
  {
    id: "anfragen",
    title: "Anfragen über die Formulare",
    body: [
      "Auf der Website gibt es drei Formulare: die Anfrage für Fahrzeugaufbereitung, die Angebotsanfrage von PaintFix Aviation und die Anforderung von Lieferantenunterlagen. Wir verarbeiten die Angaben, die Sie dort machen:",
      {
        list: [
          "Fahrzeug: gewählte Leistungen, Fahrzeugklasse, Fahrzeug, Wunschtermin, Name, Telefon, E-Mail-Adresse und Ihre Nachricht",
          "Aviation-Angebot: Unternehmen, Name, E-Mail-Adresse, Telefon, Luftfahrzeugmuster, Kennzeichen, Flughafen, Zeitfenster, Leistungen und Ihre Hinweise",
          "Lieferantenunterlagen: Unternehmen und geschäftliche E-Mail-Adresse",
        ],
      },
      "Wir nutzen die Angaben nur, um Ihre Anfrage zu beantworten, einen Termin abzustimmen und ein Angebot zu erstellen. Rechtsgrundlage ist die Durchführung vorvertraglicher Maßnahmen auf Ihre Anfrage (Art. 6 Abs. 1 lit. b DSGVO). Ohne die Pflichtangaben können wir die Anfrage nicht bearbeiten.",
      "Nach dem Absenden erhalten Sie bei der Fahrzeug-Anfrage und der Aviation-Angebotsanfrage eine Bestätigung an die angegebene E-Mail-Adresse. Sie enthält nur feste Texte und Ihre Auswahl, keine Freitexte aus dem Formular.",
      "Zum Schutz vor automatisierten Spam-Einsendungen prüfen wir beim Absenden ein für Menschen unsichtbares Feld und die Zeit, die das Ausfüllen gedauert hat. Dafür werden keine Daten an andere Anbieter übermittelt.",
    ],
  },
  {
    id: "mailversand",
    title: "E-Mail-Versand",
    body: [
      "Die Formulare versenden wir über den E-Mail-Dienst Resend (Resend, Inc., USA). Resend erhält dafür den Inhalt der Nachricht, Ihre E-Mail-Adresse als Antwort- bzw. Empfängeradresse und technische Versanddaten. Mit Resend besteht ein Vertrag zur Auftragsverarbeitung (Art. 28 DSGVO). Für die Übermittlung in die USA gilt das zu Vercel Gesagte entsprechend: Angemessenheitsbeschluss zum EU-US Data Privacy Framework, soweit Resend danach zertifiziert ist, und Standardvertragsklauseln der EU-Kommission.",
      "Wenn Sie uns direkt per E-Mail oder Telefon kontaktieren, verarbeiten wir Ihre Angaben ebenfalls nur zur Bearbeitung Ihres Anliegens (Art. 6 Abs. 1 lit. b oder f DSGVO).",
    ],
  },
  {
    id: "speicherdauer",
    title: "Speicherdauer",
    body: [
      "Anfragen löschen wir, sobald sie erledigt sind und kein Auftrag zustande kommt, spätestens nach zwölf Monaten. Wird aus der Anfrage ein Auftrag, bewahren wir die Unterlagen so lange auf, wie es Handels- und Steuerrecht vorschreiben (§ 257 HGB, § 147 AO), je nach Art des Dokuments sechs bis zehn Jahre.",
    ],
  },
  {
    id: "browser",
    title: "Speicher im Browser",
    body: [
      "Wechseln Sie zwischen dem Fahrzeugbereich und der englischen Aviation-Seite, merkt sich die Website im Sitzungsspeicher Ihres Browsers (sessionStorage) für einen Seitenwechsel, welcher Bereich als Nächstes kommt, damit der Übergang ohne Flackern läuft. Gespeichert wird nur das Wort „car“ oder „av“, keine Angaben zu Ihrer Person. Der Eintrag wird beim nächsten Seitenaufruf gelöscht, spätestens wenn Sie den Tab schließen.",
      "Diese Speicherung ist für die von Ihnen aufgerufene Darstellung erforderlich (§ 25 Abs. 2 Nr. 2 TDDDG).",
    ],
  },
  {
    id: "links",
    title: "Links zu anderen Anbietern",
    body: [
      "Der Link „Route planen“ öffnet Google Maps, Telefon- und E-Mail-Links öffnen die entsprechende App auf Ihrem Gerät. Erst wenn Sie einen solchen Link anklicken, stellt Ihr Gerät eine Verbindung zu diesem Anbieter her. Für die Verarbeitung dort ist der jeweilige Anbieter verantwortlich.",
    ],
  },
  {
    id: "rechte",
    title: "Ihre Rechte",
    body: [
      "Sie haben das Recht auf Auskunft über Ihre bei uns gespeicherten Daten (Art. 15 DSGVO), auf Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18) und Datenübertragbarkeit (Art. 20). Ein Anruf oder eine kurze Nachricht an die Kontaktdaten im Impressum genügt.",
      "Widerspruchsrecht: Soweit wir Daten auf Grundlage unseres berechtigten Interesses verarbeiten (Art. 6 Abs. 1 lit. f DSGVO), können Sie aus Gründen, die sich aus Ihrer besonderen Situation ergeben, jederzeit widersprechen (Art. 21 DSGVO).",
      "Sie können sich außerdem bei einer Datenschutz-Aufsichtsbehörde beschweren. Für uns zuständig ist die Landesbeauftragte für Datenschutz und Informationsfreiheit Nordrhein-Westfalen, Kavalleriestraße 2–4, 40213 Düsseldorf.",
      "Eine automatisierte Entscheidungsfindung oder ein Profiling findet nicht statt.",
    ],
  },
  {
    id: "sicherheit",
    title: "Sicherheit",
    body: [
      "Die Website ist nur verschlüsselt über HTTPS erreichbar. Formulare übertragen Ihre Angaben verschlüsselt an unseren Server.",
    ],
  },
];
