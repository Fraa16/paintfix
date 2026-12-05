import Image from "next/image";
import Link from "next/link";
import type { ReactNode } from "react";
import { AvLogo } from "@/components/aviation/Logo";
import { CarButton } from "@/components/fahrzeug/Button";
import { OpeningStatus } from "@/components/shared/OpeningStatus";
import { hasOpeningHours } from "@/lib/opening-hours";
import { focusAreas, leasingBand } from "@/content/fahrzeug";
import { focusHref } from "@/content/leistungen";
import { altText, media } from "@/content/media";
import { site } from "@/content/site";
import { cx } from "@/lib/cx";
import { LightSweep } from "./LightSweep";
import { sectionH2 as h2, FocusTile, Mono, ProcessRows, SectionHead } from "./ui";

/*
 * Startseite Fahrzeug, Design „Licht auf Lack“ (Redesign 11/2026).
 * Dunkel und bildgeführt, große Größenkontraste (Mona Sans 600, Breite 100), Daten in Geist Mono.
 * Wiederkehrendes Motiv: Licht auf schwarzem Lack (Lichtkante im Hero, Text leuchtet beim Scrollen auf).
 * Texte aus content/ und README wie bisher; neu sind nur Etiketten (Vorher/Nachher, Abschnittsnummern).
 */

type Step = { title: string; text: string };

/** Ablauf: Texte nach README 8.1 Punkt 5, überarbeitet 11/2026 (stehen nicht in content/). */
export const STEPS: ReadonlyArray<Step> = [
  {
    title: "Anfrage",
    text: "Online, telefonisch oder direkt bei uns. Sie nennen Fahrzeug und gewünschte Leistung.",
  },
  {
    title: "Festpreis",
    text: "Nach einer kostenlosen Begutachtung erhalten Sie einen verbindlichen Festpreis. Wir fangen erst an, wenn Sie zugesagt haben.",
  },
  {
    title: "Aufbereitung",
    text: "In unserer Halle in Telgte, mit Produkten, die wir für jedes Material passend auswählen.",
  },
  {
    title: "Übergabe",
    text: "Sie bekommen Ihr Fahrzeug zurück und sehen genau, was gemacht wurde. Umfangreichere Arbeiten dokumentieren wir mit einem Fotoprotokoll.",
  },
];

/**
 * Hero: Lichtkante über das ganze Bild. Text unten links auf etwa halber Breite, damit das Bild
 * wirkt (Kundenwunsch 11/2026); Verläufe nur oben für den Header und hinter dem Text.
 */
export function ConceptHero() {
  return (
    <section
      aria-labelledby="hero-title"
      className="relative h-svh max-h-[1080px] min-h-[640px] overflow-hidden bg-car-ink text-car-on-ink [--focus:var(--car-on-ink)]"
    >
      <LightSweep />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,color-mix(in_srgb,var(--car-ink)_55%,transparent)_0%,transparent_16%,transparent_52%,color-mix(in_srgb,var(--car-ink)_82%,transparent)_100%)]"
      />
      {/* Auf breiten Bildschirmen zusätzlich ein weicher Schatten links unten hinter dem Text. */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 max-wide:hidden bg-[radial-gradient(ellipse_60%_55%_at_0%_100%,color-mix(in_srgb,var(--car-ink)_70%,transparent)_0%,transparent_100%)]"
      />
      <div className="pointer-events-none absolute inset-x-0 bottom-0">
        <div className="mx-auto max-w-car px-car-gutter pb-[clamp(24px,4.5vh,56px)]">
          <p className="flex flex-wrap justify-between gap-x-6 gap-y-2 text-car-on-ink-muted">
            <Mono>Fahrzeugaufbereitung in Telgte bei Münster</Mono>
            {/* KI-Bildpaar (media.ts): als Symbolbild gekennzeichnet (UWG § 5, KI-VO Art. 50). */}
            <Mono>Symbolbild, KI-generiert</Mono>
          </p>
          <div className="@container mt-5">
            <h1
              id="hero-title"
              className="text-car-display leading-[0.86] font-semibold tracking-[-0.045em]"
            >
              <span className="block overflow-hidden pb-[0.06em]">
                <span data-rvm="80" className="block">
                  Perfektion
                </span>
              </span>
              <span className="block overflow-hidden pb-[0.06em]">
                <span data-rvm="190" className="block">
                  liegt im Detail.
                </span>
              </span>
            </h1>
          </div>
          <div
            data-rv="360"
            className="mt-[clamp(20px,3vh,32px)] flex flex-wrap items-end justify-between gap-x-10 gap-y-6"
          >
            <p className="max-w-[460px] text-[clamp(15px,1.1vw,17px)] leading-[1.6] text-pretty text-car-on-ink-soft">
              Smart Repair, Lackkorrektur, Leasingrückgabe und Autoaufbereitung innen wie außen, in
              unserer Halle in Telgte bei Münster. Erst sehen wir uns Ihr Fahrzeug an, kostenlos.
              Dann nennen wir einen Festpreis, bevor wir anfangen.
            </p>
            <div className="pointer-events-auto flex flex-wrap items-center gap-x-8 gap-y-4">
              <CarButton href="/anfrage" variant="light" size="cta" arrow>
                Termin anfragen
              </CarButton>
              <Link
                href="/leistungen"
                className="border-b border-car-on-ink/40 pb-1 text-[15px] font-semibold transition-colors hover:border-car-on-ink"
              >
                Leistungen und Preise
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

/** Haltung: großer Satz, der beim Scrollen Zeile für Zeile aufleuchtet, daneben Eckdaten. */
export function Statement() {
  const lines = [
    "Steinschlag auf der Haube,",
    "Kratzer von der Waschanlage,",
    "Flecken im Polster.",
    "Wir sehen es uns an und nennen",
    "den Preis, bevor wir anfangen.",
  ];
  const facts: Array<[string, ReactNode]> = [
    ["Halle", `${site.street}, ${site.postalCode} ${site.city}`],
    ["Produkte", "Nach Material gewählt, unter anderem CarPro"],
    ["Begutachtung", "Kostenlos, Festpreis vor Beginn"],
    [
      hasOpeningHours ? "Heute" : "Öffnungszeiten",
      <span key="status" className="inline-flex items-center gap-2.5">
        <OpeningStatus />
      </span>,
    ],
  ];
  return (
    <section
      aria-label="Über PaintFix"
      className="bg-car-ink py-car-section text-car-on-ink [--focus:var(--car-on-ink)]"
    >
      <div className="mx-auto grid max-w-car grid-cols-[repeat(auto-fit,minmax(min(100%,300px),1fr))] gap-x-[clamp(40px,6vw,120px)] gap-y-14 px-car-gutter wide:grid-cols-[1fr_minmax(280px,360px)]">
        <p className="text-car-statement leading-[1.08] font-medium tracking-[-0.025em]">
          {lines.map((l) => (
            // Unter 980px fließt der Satz frei, darüber mit den gesetzten Zeilenumbrüchen.
            <span key={l} className="pf-lit wide:block">
              {l}{" "}
            </span>
          ))}
        </p>
        <dl className="self-end border-t border-car-ink-line">
          {facts.map(([k, v]) => (
            <div
              key={k}
              className="grid grid-cols-[110px_1fr] gap-4 border-b border-car-ink-line py-4"
            >
              <dt>
                <Mono className="text-car-on-ink-muted">{k}</Mono>
              </dt>
              <dd className="text-[14px] leading-[1.5] text-car-on-ink-soft">{v}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}

/**
 * Schwerpunkte (#leistungen) als große Bildkacheln, zweite Spalte versetzt (editorial). Die Kachel
 * ist ein Link auf die Seite der Leistung; ihr Name beginnt mit der Nummer (Test „focus areas link“).
 * Der Versatz ist ein transform am <li> (Reveals sitzen deshalb am inneren Element).
 */
export function FocusTiles() {
  return (
    <section
      id="leistungen"
      aria-labelledby="leistungen-title"
      className="overflow-x-clip bg-car-ink pb-[calc(var(--car-section)+clamp(0px,8vw,140px))] text-car-on-ink [--focus:var(--car-on-ink)]"
    >
      <div className="mx-auto max-w-car px-car-gutter">
        <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,420px),1fr))] items-end gap-x-16 gap-y-8">
          <SectionHead
            no="01"
            label="Schwerpunkte"
            id="leistungen-title"
            title="Worauf wir uns spezialisiert haben."
          />
          <Link
            href="/leistungen"
            className="justify-self-start border-b border-car-on-ink/40 pb-1 text-[15px] font-semibold transition-colors hover:border-car-on-ink wide:justify-self-end"
          >
            Alle Leistungen und Preise
          </Link>
        </div>
        <ul className="mt-[clamp(48px,6vw,96px)] grid gap-x-[clamp(16px,2vw,32px)] gap-y-[clamp(40px,5vw,72px)] wide:grid-cols-2">
          {focusAreas.map((f, i) => (
            <li key={f.id} className="wide:even:translate-y-[clamp(0px,8vw,140px)]">
              <div data-rv={i % 2 ? 120 : 0}>
                <FocusTile id={f.id} no={String(i + 1).padStart(2, "0")} />
              </div>
            </li>
          ))}
        </ul>
        <p className="mt-[clamp(40px,5vw,64px)] text-car-on-ink-muted">
          <Mono>Bilder: Symbolbilder, KI-generiert</Mono>
        </p>
      </div>
    </section>
  );
}

/** Ablauf (#ablauf) auf Weiß: vier große Zeilen, die beim Scrollen aufleuchten. */
export function ProcessLines() {
  return (
    <section id="ablauf" aria-labelledby="ablauf-title" className="bg-car-bg py-car-section">
      <div className="mx-auto max-w-car px-car-gutter">
        <SectionHead
          no="02"
          label="Ablauf"
          id="ablauf-title"
          title="So läuft Ihr Termin ab."
          tone="light"
        />
        <ProcessRows steps={STEPS} />
      </div>
    </section>
  );
}

/** Leasingrückgabe: Bild der Prüflampe über die halbe Breite, daneben Aussage und drei Schritte. */
export function LeasingStatement() {
  const t = leasingBand;
  return (
    <section
      aria-labelledby="leasing-title"
      className="grid bg-car-ink text-car-on-ink [--focus:var(--car-on-ink)] wide:grid-cols-2"
    >
      <div className="relative min-h-[60vw] overflow-hidden wide:min-h-[min(100vh,880px)]">
        <Image
          src={media.carSvcLeasing.src}
          alt={altText("carSvcLeasing")}
          fill
          sizes="(min-width: 980px) 50vw, 100vw"
          className="object-cover"
        />
        <p className="absolute bottom-5 left-car-gutter text-car-on-ink-muted">
          <Mono>Symbolbild, KI-generiert</Mono>
        </p>
      </div>
      <div className="flex flex-col justify-between gap-14 px-car-gutter py-car-section wide:pl-[clamp(40px,5vw,96px)]">
        <div>
          <p className="flex gap-6 border-t border-car-ink-line pt-4 text-car-on-ink-muted">
            <Mono>03</Mono>
            <Mono>{t.label}</Mono>
          </p>
          <h2 id="leasing-title" data-rv="0" className={cx(h2, "mt-[clamp(28px,4vw,56px)]")}>
            {t.title}
          </h2>
          <p className="mt-7 max-w-[480px] text-[17px] leading-[1.6] text-pretty text-car-on-ink-soft">
            {t.text}
          </p>
        </div>
        <div>
          <ol className="border-t border-car-ink-line">
            {t.steps.map((s, i) => (
              <li
                key={s.t}
                className="grid grid-cols-[40px_1fr] gap-x-4 border-b border-car-ink-line py-5"
              >
                <Mono className="pt-1 text-car-on-ink-muted">{String(i + 1).padStart(2, "0")}</Mono>
                <span>
                  <span className="block text-[18px] font-semibold">{s.t}</span>
                  <span className="mt-1.5 block text-[14px] leading-[1.55] text-car-on-ink-muted">
                    {s.d}
                  </span>
                </span>
              </li>
            ))}
          </ol>
          <div className="mt-9 flex flex-wrap items-center gap-x-8 gap-y-4">
            <CarButton href="/anfrage?leistungen=leasing" variant="light" size="cta" arrow>
              {t.cta}
            </CarButton>
            <Link
              href={focusHref("leasing")}
              className="border-b border-car-on-ink/40 pb-1 text-[15px] font-semibold transition-colors hover:border-car-on-ink"
            >
              {t.more}
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}

/**
 * Aviation: Vorfeld bei Nacht über die ganze Breite, als ein Link (Regel 5: Navy und Aviation-Schrift
 * nur hier und im Curtain).
 */
export function AviationTeaser() {
  return (
    <section className="bg-av-navy text-av-cream">
      <Link
        href="/aviation"
        className="group relative block min-h-[min(88vh,820px)] overflow-hidden [--focus:var(--av-gold)] focus-visible:-outline-offset-8"
      >
        <Image
          src={media.avRamp.src}
          alt={altText("avRamp")}
          fill
          sizes="100vw"
          className="object-cover object-[60%_50%] opacity-80 transition-[scale] duration-[1.6s] ease-(--ease-out) group-hover:scale-[1.03] motion-reduce:transition-none"
        />
        <span
          aria-hidden="true"
          className="absolute inset-0 bg-[linear-gradient(180deg,color-mix(in_srgb,var(--av-navy)_80%,transparent)_0%,transparent_45%,color-mix(in_srgb,var(--av-navy)_90%,transparent)_100%)]"
        />
        <span className="relative mx-auto flex min-h-[min(88vh,820px)] max-w-car flex-col justify-between gap-10 px-car-gutter py-[clamp(40px,6vw,88px)]">
          <span className="flex flex-wrap items-center justify-between gap-6">
            <AvLogo />
            <Mono className="text-av-on-navy-muted">04 · Business Aviation</Mono>
          </span>
          <span className="flex flex-wrap items-end justify-between gap-x-12 gap-y-8">
            <span className="max-w-[22ch] font-serif text-[clamp(32px,4.4vw,72px)] leading-[1.04] font-normal tracking-[-0.01em] text-balance">
              Business Aviation betreuen wir in einem eigenen Bereich, mit eigenem Team und eigener
              Kalkulation.
            </span>
            <span className="inline-flex items-center gap-4 text-[12px] tracking-[0.2em] uppercase">
              Zur Flugzeugaufbereitung
              <span
                aria-hidden="true"
                className="block h-px w-11 bg-av-gold transition-[width] duration-500 group-hover:w-20"
              />
            </span>
          </span>
        </span>
      </Link>
    </section>
  );
}

/** Standort und Anfrage (#standort): die Adresse als große Typografie, Daten in Mono. */
export function Visit() {
  const rows: Array<[string, ReactNode]> = [
    ["Öffnungszeiten", site.hoursText],
    [
      "Telefon",
      <a key="tel" href={site.phoneHref} className="hover:text-car-red">
        {site.phoneDisplay}
      </a>,
    ],
    [
      "E-Mail",
      <a key="mail" href={`mailto:${site.email}`} className="hover:text-car-red">
        {site.email}
      </a>,
    ],
    ["Anfahrt", "Zwischen Münster und Warendorf, mit Parkplätzen direkt an der Halle."],
  ];
  return (
    <section id="standort" aria-labelledby="standort-title" className="bg-car-bg py-car-section">
      <div className="mx-auto max-w-car px-car-gutter">
        <p className="flex gap-6 border-t border-car-ink pt-4 text-car-muted">
          <Mono>05</Mono>
          <Mono>Standort</Mono>
          <span className="ml-auto inline-flex items-center gap-2.5 font-mono text-[11px] tracking-[0.06em] text-car-text uppercase">
            <OpeningStatus />
          </span>
        </p>
        <h2
          id="standort-title"
          data-rv="0"
          className="mt-[clamp(32px,5vw,72px)] text-car-address leading-[0.9] font-semibold tracking-[-0.045em]"
        >
          {site.street}
          <span className="block text-car-muted">
            {site.postalCode} {site.city}
          </span>
        </h2>
        <div className="mt-[clamp(48px,6vw,88px)] grid grid-cols-[repeat(auto-fit,minmax(min(100%,420px),1fr))] items-end gap-x-16 gap-y-12">
          <dl className="border-t border-car-line">
            {rows.map(([k, v]) => (
              <div
                key={k}
                className="grid grid-cols-[130px_1fr] gap-4 border-b border-car-line py-4"
              >
                <dt>
                  <Mono className="text-car-muted">{k}</Mono>
                </dt>
                <dd className="text-[15px] leading-[1.5]">{v}</dd>
              </div>
            ))}
          </dl>
          <div className="flex flex-wrap items-center gap-3 wide:justify-end">
            <CarButton href="/anfrage" size="cta" arrow>
              Termin anfragen
            </CarButton>
            <CarButton href={site.mapsUrl} size="cta" variant="secondary">
              Route planen
            </CarButton>
          </div>
        </div>
      </div>
    </section>
  );
}
