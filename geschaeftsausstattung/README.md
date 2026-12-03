# Geschäftsausstattung PaintFix

Auftrag 2026-10-03 (Chatifa für PaintFix, Auftragsdatum 04.11.2026). Gehört nicht zur Website;
liegt nur im selben Repository, damit Schriften, Farben und Leistungsnamen dieselbe Quelle haben.

**Stand 03.12.2026: Entwürfe.** Alle Angaben stehen in `src/daten.py`; Platzhalter sind dort
markiert (Funktion, E-Mail, Web, offizielle Anschrift, Freigabe des Leitsatzes).

## Inhalt von `out/`

| Ordner                 | Dateien                                                     | Verwendung                  |
| ---------------------- | ----------------------------------------------------------- | --------------------------- |
| `visitenkarten/`       | je Marke eine PDF (Vorder- und Rückseite), Vorschau-PNG     | an die Druckerei            |
| `briefpapier-lexware/` | je Marke eine zweiseitige A4-PDF, Logo-PNG, Vorschau-PNG    | in Lexware Office hochladen |
| `protokolle/`          | 3 Protokolle als ausfüllbare PDF und als Word, Vorschau-PNG | im Betrieb                  |

## Visitenkarten

- 85 × 55 mm, 2 mm Beschnitt rundum (PDF 89 × 59 mm), TrimBox und BleedBox gesetzt,
  Sicherheitsabstand 4 mm, Schriften eingebettet.
- CMYK mit einfacher Umrechnung der Website-Farben, große Schwarzflächen als Tiefschwarz
  (C60 M50 Y40 K100). Vor dem Druck einen Proof der Druckerei anfordern, besonders für Navy und
  Rot.
- Druck und Versand von 500 Stück gehören zum Auftrag. Bei der Bestellung: 85 × 55 mm, 2 mm
  Beschnitt, beidseitig, PDF so hochladen, wie es ist.
- Die markierte Fläche auf der Rückseite bekommt den QR-Code, sobald die Domain feststeht. Er
  zeigt auf einen kurzen Pfad (z. B. `/karte`), der auf die Startseite weiterleitet: So muss nie
  neu gedruckt werden, wenn sich eine Seite ändert, und die Analytics zählen Besuche von der Karte.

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
- Der Hinweis „Gemäß § 19 UStG wird keine Umsatzsteuer berechnet.“ gehört auf jede Rechnung (als
  Textbaustein in Lexware), nicht auf die Website.

## Protokolle

1. **Fahrzeugannahme und Übergabe** (2 Seiten): Auftrag, Kunde, Fahrzeug, Leistungen, Festpreis,
   Zustand bei Annahme, Fotoprotokoll, Unterschriften bei Annahme und Übergabe.
2. **Leasing-Check und Zustandsbericht** (1 Seite): Befunde mit Einstufung Gebrauchsspur oder
   Schaden, Empfehlung, Festpreis je Position, Freigabe.
3. **Arbeitsbericht · Work report** (1 Seite, Deutsch und Englisch): Luftfahrzeug, Zeitfenster,
   Checkliste der Leistungen, Befunde an die Technik, Fertigmeldung an Ops, Freigabe.

Die PDFs sind ausfüllbar (am Bildschirm oder ausgedruckt). Die Word-Dateien nutzen Arial, weil
die Markenschriften auf fremden Rechnern fehlen. Leistungsnamen kommen aus `content/` der Website.
Inhalte und Felder sind ein Vorschlag, bis PaintFix sie freigibt.

## Neu erzeugen

```bash
python3 -m venv .venv && .venv/bin/pip install -r geschaeftsausstattung/requirements.txt
.venv/bin/python geschaeftsausstattung/build.py
```

Schriften kommen aus `app/fonts` (freie Lizenzen, siehe `app/fonts/LICENSE.md`); statische
Schnitte entstehen beim ersten Lauf in `build/` (nicht im Repository).
