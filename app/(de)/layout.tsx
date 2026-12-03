import type { Metadata } from "next";
import type { ReactNode } from "react";
import { Analytics } from "@vercel/analytics/next";
import "../globals.css";
import { mona, mono, serif } from "../fonts";
import { siteUrl } from "@/lib/site-url";
import { SmoothScroll } from "@/components/shared/SmoothScroll";
import { Reveals } from "@/components/shared/motion/Reveals";
import { bootScript } from "@/components/shared/motion/boot";
import { earlyRevealScript } from "@/components/shared/motion/early";
import { Curtain } from "@/components/shared/curtain/Curtain";

/** Root-Layout für alle deutschen Seiten (Fahrzeug und /aviation). */
export const metadata: Metadata = {
  metadataBase: siteUrl,
  title: { default: "PaintFix | Fahrzeugaufbereitung in Telgte", template: "%s | PaintFix" },
  // Bild je Bereich: opengraph-image.jpg in (fahrzeug)/ und aviation/.
  openGraph: { siteName: "PaintFix", locale: "de_DE", type: "website" },
  twitter: { card: "summary_large_image" },
};

export default function GermanRootLayout({ children }: { children: ReactNode }) {
  return (
    <html
      lang="de"
      data-scroll-behavior="smooth"
      suppressHydrationWarning
      className={`${mona.variable} ${serif.variable} ${mono.variable}`}
    >
      <body>
        {/* Vor dem ersten Paint: Bewegung erlaubt? Curtain-Übergabe? (boot.ts) */}
        <script dangerouslySetInnerHTML={{ __html: bootScript }} />
        {/* Markenwechsel-Blende vor dem Inhalt: deckt beim Neuladen ab dem ersten Paint (Curtain.tsx) */}
        <Curtain />
        {children}
        {/* Nach dem Inhalt, vor der Hydration: Reveal-Verzögerungen, sichtbare Reveals starten (early.ts) */}
        <script
          dangerouslySetInnerHTML={{
            __html: earlyRevealScript(process.env.NODE_ENV === "production"),
          }}
        />
        <SmoothScroll />
        <Reveals />
        {/* Vercel Web Analytics: ohne Cookies, Skript von der eigenen Domain (/_vercel/insights), also
            kein Drittanbieter-Request (Regel 10). Nur in Builds auf Vercel; lokal und in Tests aus. */}
        {process.env.VERCEL === "1" && <Analytics />}
      </body>
    </html>
  );
}
