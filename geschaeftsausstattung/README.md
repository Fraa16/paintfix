# Geschäftsausstattung PaintFix

Auftrag 2026-10-03 (Chatifa für PaintFix, Auftragsdatum 04.11.2026). Gehört nicht zur Website;
liegt nur im selben Repository, damit Schriften, Farben und Leistungsnamen dieselbe Quelle haben.

**Stand 05.12.2026: Version 2, überarbeitet nach der Rückmeldung von PaintFix.** Das
Erscheinungsbild bleibt. Neu: Rechnungsmuster mit Umsatzsteuer, größeres Logo, kräftigere Linien
und kleine Schriften, Fahrzeugskizze und neue Felder in den Protokollen, echte Unterschriftsfelder,
anklickbare Kontrollkästchen auch in Word, bearbeitbare Originale. Alle Angaben stehen in
`src/daten.py`; Platzhalter sind dort markiert (E-Mail, Web, Steuernummer, USt-IdNr., Bank,
Zahlungsziel, Aviation-Leitsatz).

## Inhalt von `out/`

| Ordner                 | Dateien                                                                  | Verwendung                  |
| ---------------------- | ------------------------------------------------------------------------ | --------------------------- |
| `visitenkarten/`       | je Marke eine PDF (Vorder- und Rückseite), Vorschau-PNG                  | an die Druckerei            |
| `briefpapier-lexware/` | je Marke Briefpapier-PDF, Logo-PNG, Rechnungsmuster-PDF, Vorschau-PNG    | in Lexware Office           |
| `protokolle/`          | 3 Protokolle als ausfüllbare PDF und als Word, Vorschau-PNG              | im Betrieb                  |
| `originale/`           | Visitenkarten und Briefpapier als SVG, Logos (SVG, PDF), Schriften (TTF) | zum Bearbeiten, für Grafiker |

## Visitenkarten

- 85 × 55 mm, 2 mm Beschnitt rundum (PDF 89 × 59 mm), TrimBox und BleedBox gesetzt,
  Sicherheitsabstand 4 mm, Schriften eingebettet.
- CMYK mit einfacher Umrechnung der Website-Farben, große Schwarzflächen als Tiefschwarz
  (C60 M50 Y40 K100). Vor dem Druck einen Proof der Druckerei anfordern, besonders für Navy und
  Rot.
- Druck und Versand von 500 Stück gehören zum Auftrag. Bei der Bestellung: 85 × 55 mm, 2 mm
  Beschnitt, beidseitig, PDF so hochladen, wie es ist.
- **Erst nach dem Umzug drucken:** PaintFix zieht in nächster Zeit um (Stand 05.12.2026), die
  Anschrift steht auf der Rückseite. Neue Anschrift in `src/daten.py` eintragen und neu erzeugen;
  Briefpapier und Protokolle ebenso.
- Die markierte Fläche auf der Rückseite bekommt den QR-Code, sobald die Domain feststeht. Er
  zeigt auf `/karte` bzw. `/aviation/karte` (Weiterleitung in `next.config.ts`, steht seit 11.12.2026): So muss nie
  neu gedruckt werden, wenn sich eine Seite ändert, und die Analytics zählen Besuche von der Karte.
- Leitsatz Automotive „Perfektion liegt im Detail.“ (festgelegt 05.12.2026). Der Aviation-Leitsatz
  folgt der Website und ist offen; vor dem Druck der Aviation-Karte ersetzen.

## Briefpapier für Lexware Office

Laut Lexware-Hilfe („Rechnungsvorlage: Firmenlogo und Briefpapier anpassen“, Stand 29.09.2026):

- Upload unter Einstellungen → Drucklayout → Logo & Briefpapier, Bereich **Briefpapier**.
- **Seite 1** der PDF ist der Hintergrund der ersten Belegseite, **Seite 2** der aller Folgeseiten.
- Seitenränder unter Dokumenteinstellungen so setzen, dass der Inhalt das Briefpapier nicht
  überlappt. Startwerte zum Prüfen in der Vorschau: erste Seite oben 4,5 cm, Folgeseiten oben
  3,0 cm, links 2,5 cm, rechts 2,0 cm, unten 3,0 cm.
- Bankverbindung, Steuernummer und Fußzeile **in Lexware eintragen**, nicht ins Briefpapier:
  Angaben, die nur auf dem Briefpapier stehen, landen nicht in den Daten der E-Rechnung. Deshalb
  enthält das Briefpapier nur Logo, Kontaktzeilen, Linie und Falzmarken.
- Logo-PNG (`logo-*_lexware_800px.png`, 800 px breit) für Layouts ohne Briefpapier, z. B. für
  E-Rechnungen. Lexware: PNG oder JPEG, max. 800 × 230 px, max. 2 MB.
- Layouts: Versionen M und L erlauben 2 Drucklayouts, ab XL bis zu 9. Für zwei Marken reichen 2,
  solange beide Layouts auch für E-Rechnungen taugen; sonst XL. Mit dem Lexware-Zugang prüfen.

## Rechnungen

PaintFix ist seit 12/2026 regelbesteuert. Der Hinweis nach § 19 UStG (Kleinunternehmer) entfällt
und darf nicht mehr auf Rechnungen stehen. Die Rechnungsmuster (`rechnungsmuster-*.pdf`) zeigen
den Aufbau; Lexware erzeugt die Rechnungen selbst.

**Pflichtangaben** (§ 14 Abs. 4 UStG), im Muster enthalten: Name und Anschrift von PaintFix und
Kunde, Steuernummer **oder** USt-IdNr., Rechnungsdatum, fortlaufende Rechnungsnummer, Menge und
Art der Leistung, Leistungsdatum, Nettobetrag, Steuersatz und Steuerbetrag (19 %), Gesamtbetrag.
Dazu das Zahlungsziel. Die Website nennt Bruttopreise; auf der Rechnung steht z. B. Lackkorrektur
einstufig, Limousine & Kombi: 293,28 € netto + 55,72 € MwSt. = 349,00 €.

**In Lexware einrichten:** Steuernummer und USt-IdNr. in den Firmendaten, Besteuerung
„Regelbesteuerung“, Zahlungsbedingungen mit Zahlungsziel, Bankverbindung. Steuernummer, USt-IdNr.,
Bank und Zahlungsziel sind noch Platzhalter (`src/daten.py`). Vor der ersten Rechnung mit dem
Steuerberater abstimmen.

**Nummernkreise:** Lexware vergibt je Belegart einen Nummernkreis mit einem Kürzel von bis zu zwei
Zeichen; als Platzhalter gibt es nur `{JJJJ}`, `{JJ}` und `{MM}` (Lexware-Hilfe, Artikel 548053
und 548680). Vorschlag für getrennte Kreise: `FZ-2026-0001` (Automotive) und `AV-2026-0001`
(Aviation). Ob Lexware **zwei** Rechnungs-Nummernkreise in einem Konto führt, steht nicht in der
Hilfe: beim Lexware-Support fragen. Geht es nicht, ist ein gemeinsamer Kreis für beide Marken
rechtlich in Ordnung (fortlaufend und eindeutig); die Marke erkennt man am Drucklayout.

**Aviation zweisprachig:** Titel, Einleitung, Positionen und Schlusstext schreibt man in Lexware
frei, also auch zweisprachig (wie im Muster). Die festen Beschriftungen (Rechnungsnr., Menge,
Summen) setzt Lexware in einer Sprache: Deutsch, ab Version XL auch Englisch (Lexware, „Rechnungen
auf Englisch schreiben“). Zweisprachige feste Beschriftungen sind nicht dokumentiert; Alternative:
je Kunde ein deutsches oder englisches Layout. Für Aviation-Kunden im Ausland (Reverse-Charge oder
Steuerbefreiung) die Rechnungstexte mit dem Steuerberater festlegen.

## Protokolle

1. **Fahrzeugannahme und Übergabe** (3 Seiten): Auftrag, Kunde, Fahrzeug mit FIN (17 Kästchen),
   Tank-/Akkustand und Kontrollleuchten, Leistungen und Zusatzleistungen, Festpreis inkl. MwSt.,
   Kundenwünsche. Seite 2: Fahrzeugskizze, 10 Befunde, Fotoprotokoll, Unterschriften bei Annahme.
   Seite 3: Übergabe mit Arbeiten, Abweichungen, Beanstandungen, Endbetrag, Pflegehinweisen.
2. **Leasing-Check und Zustandsbericht** (2 Seiten): Kunde und Fahrzeug wie oben, Leasingdaten,
   Fahrzeugskizze, Kundenwünsche, 16 Befunde mit Einstufung Gebrauchsspur oder Schaden und
   Festpreis inkl. MwSt., Freigabe durch den Kunden, Unterschriften.
3. **Arbeitsbericht · Work report** (2 Seiten, Deutsch und Englisch): Auftrags-Nr., Betreiber,
   Muster, Kennzeichen, Seriennummer (MSN), Vorschäden vor Beginn, Checkliste der Leistungen,
   Personal und Arbeitszeit, Material mit Artikel- und Chargennummer, Befunde an die Technik,
   FOD-Kontrolle, Endkontrolle, Abschluss der Arbeiten (UTC). Hinweis im Bericht: keine technische
   Freigabe des Luftfahrzeugs, ersetzt keine Freigabebescheinigung (CRS).

**Ausfüllen am Bildschirm**

- PDF: Textfelder, anklickbare Kontrollkästchen und Unterschriftsfelder. Unterschreiben in Adobe
  Acrobat Reader per Klick ins Feld (digitale ID) oder mit „Ausfüllen und unterschreiben“, in
  Apple Vorschau mit dem Werkzeug „Signatur“. Schäden in der Skizze mit dem Zeichen- oder
  Kommentarwerkzeug der PDF-App markieren. Ausgedruckt bleiben Linien und Kästchen sichtbar.
- Word: Kontrollkästchen per Klick (Word 2010 oder neuer), Unterschrift als Bild in das Bildfeld
  einfügen, Text direkt in die Tabellenzellen schreiben. Arial, weil die Markenschriften auf
  fremden Rechnern fehlen. Darstellung in LibreOffice geprüft.

Leistungsnamen kommen aus `content/` der Website. Inhalte und Felder sind ein Vorschlag, bis
PaintFix sie freigibt.

## Originale zum Bearbeiten

`out/originale/`: Visitenkarten und Briefpapier als SVG (Text bleibt Text, öffnet in Illustrator,
Affinity, Inkscape, Figma), Logos je Marke für helle und dunkle Flächen als SVG und PDF (Schrift in
Pfade umgewandelt, braucht keine Schrift), dazu die Schriften als TTF mit Lizenz (SIL Open Font
License 1.1). Vor dem Öffnen der SVGs die Schriften installieren. Die SVGs sind RGB; für den
Druck der Visitenkarten gilt die CMYK-PDF. Quelle aller Dateien sind die Skripte in `src/`: Wer
Texte ändert, ändert `src/daten.py` und erzeugt neu.

Mona Sans heißt in den Dateien „PaintFix PF-…“, weil die Lizenz den Namen „Mona Sans“ für
geänderte Fassungen reserviert (hier: feste Schnitte aus der variablen Schrift).

## Neu erzeugen

```bash
python3 -m venv .venv && .venv/bin/pip install -r geschaeftsausstattung/requirements.txt
.venv/bin/python geschaeftsausstattung/build.py
```

Schriften kommen aus `app/fonts` (freie Lizenzen, siehe `app/fonts/LICENSE.md`); statische
Schnitte entstehen beim ersten Lauf in `build/` (nicht im Repository).
