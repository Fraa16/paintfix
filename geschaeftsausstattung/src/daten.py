"""
Alle Angaben auf Visitenkarten, Briefpapier, Rechnungsmustern und Protokollen an einer Stelle.

PLATZHALTER sind markiert: Sie werden ersetzt, sobald PaintFix sie bestätigt (Auftrag 2026-10-03,
Mitwirkungspflichten: Kontaktdaten, Protokoll-Inhalte). Nichts davon steht verstreut in den
Gestaltungsdateien.
"""

# Person auf den Visitenkarten. PLATZHALTER: Funktion und ob weitere Personen Karten bekommen.
NAME = "Arian Hassanzadeh"
FUNKTION_AUTO = "Inhaber"
FUNKTION_AV = "Inhaber"

# Telefon: von PaintFix bestätigt (14.10.2026). Aviation nutzt dieselbe Nummer (opsPhone).
TELEFON = "+49 176 60025533"

# PLATZHALTER: Domain noch nicht registriert (Stand 05.12.2026), daher neutrale Platzhalter.
EMAIL_AUTO = "hallo@domain.de"
EMAIL_AV = "ops@domain.de"
WEB_AUTO = "www.domain.de"
WEB_AV = "www.domain.de/aviation"

# Firmenanschrift und Rechtsform: von PaintFix bestätigt (05.12.2026, wie im Impressum).
# PaintFix zieht in nächster Zeit um: Visitenkarten erst mit der neuen Anschrift drucken. Nach dem
# Umzug hier und in content/site.ts (Website) ändern, dann build.py laufen lassen.
STRASSE = "Orkotten 43"
ORT = "48291 Telgte"
RECHTSFORM = "Einzelunternehmen"

# Rechnungen. PaintFix ist regelbesteuert (seit 12/2026), daher Netto, 19 % MwSt. und Brutto.
# PLATZHALTER: Steuernummer, USt-IdNr. und Bank reicht PaintFix nach. Eine der beiden
# Steuernummern muss auf jeder Rechnung stehen (§ 14 Abs. 4 UStG); einzutragen in Lexware.
STEUERNUMMER = "folgt"
UST_ID = "folgt"
BANK = "folgt"
IBAN = "folgt"
BIC = "folgt"
MWST = 19
# PLATZHALTER: Zahlungsziel in Tagen, bis PaintFix es festlegt.
ZAHLUNGSZIEL_TAGE = 14
# Vorschlag: getrennte Nummernkreise je Marke mit zweistelligem Kürzel (so viel erlaubt Lexware
# als Präfix) und Jahr. Ob Lexware zwei Rechnungs-Nummernkreise in einem Konto führt, ist nicht
# dokumentiert: vor der ersten Rechnung mit dem Lexware-Support klären (README).
RECHNUNGSNR = {"automotive": "FZ-2026-0001", "aviation": "AV-2026-0001"}

# Leitsätze wie auf der Website. „Perfektion liegt im Detail.“ von PaintFix festgelegt (05.12.2026).
# PLATZHALTER: Der Aviation-Leitsatz folgt der Website (content/aviation.json, aT1/aT2) und wird
# dort ersetzt, sobald ein neuer feststeht.
CLAIM_AUTO = ("Perfektion", "liegt im Detail.")
CLAIM_AV = ("Jede Oberfläche,", "dokumentiert.")

UNTERZEILE_AUTO = "Fahrzeugaufbereitung · Telgte"
UNTERZEILE_AV = "Business Aviation"
