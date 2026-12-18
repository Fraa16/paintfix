import type { NextConfig } from "next";

/**
 * Content Security Policy: Die Seite lädt nichts von fremden Servern (CLAUDE.md, Regel 10). Die
 * Richtlinie macht das zur Regel des Browsers: Ein versehentlich eingebautes Fremd-Skript, eine
 * Schrift von fonts.googleapis.com oder ein Tracking-Pixel wird blockiert und fällt in den Tests als
 * Konsolenfehler auf. 'unsafe-inline' braucht Next für seine Inline-Skripte (Nonces würden jede
 * Seite dynamisch machen); fremde Quellen bleiben trotzdem gesperrt. Nur in Produktion: Der
 * Entwicklungsserver braucht eval und WebSockets für Hot Reload.
 *
 * Vorschau-Deployments auf Vercel blenden die Vercel-Toolbar (vercel.live) ein; nur dort ist sie
 * erlaubt, die Produktion bleibt ohne Ausnahme.
 */
const preview = process.env.VERCEL_ENV === "preview";
const csp = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${preview ? " https://vercel.live" : ""}`,
  `style-src 'self' 'unsafe-inline'${preview ? " https://vercel.live" : ""}`,
  `img-src 'self' data: blob:${preview ? " https://vercel.live https://vercel.com" : ""}`,
  `font-src 'self'${preview ? " https://vercel.live https://assets.vercel.com" : ""}`,
  `connect-src 'self'${preview ? " https://vercel.live wss://ws-us3.pusher.com" : ""}`,
  `frame-src ${preview ? "https://vercel.live" : "'none'"}`,
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join("; ");

const securityHeaders = [
  ...(process.env.NODE_ENV === "production"
    ? [{ key: "Content-Security-Policy", value: csp }]
    : []),
  { key: "Strict-Transport-Security", value: "max-age=63072000" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  {
    key: "Permissions-Policy",
    value: "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
  },
  { key: "Cross-Origin-Opener-Policy", value: "same-origin" },
];

/**
 * Kurze Adressen für den QR-Code der Visitenkarten (geschaeftsausstattung/README.md): Die Karte
 * zeigt dauerhaft auf /karte, das Ziel lässt sich hier ändern, ohne neu zu drucken. Vorübergehende
 * Weiterleitung (307), damit Browser das Ziel nicht für immer speichern. Die UTM-Angaben
 * kennzeichnen Besuche von der Karte für die Analytics; die Canonicals der Zielseiten verhindern,
 * dass die Adressen mit Parametern in den Suchindex kommen.
 */
const cardQuery = "utm_source=visitenkarte&utm_medium=print";

const nextConfig: NextConfig = {
  async headers() {
    return [{ source: "/:path*", headers: securityHeaders }];
  },
  async redirects() {
    return [
      { source: "/karte", destination: `/?${cardQuery}`, permanent: false },
      { source: "/aviation/karte", destination: `/aviation?${cardQuery}`, permanent: false },
    ];
  },
  cacheComponents: true,
  partialPrefetching: true,
  devIndicators: false,
  experimental: {
    // Two root layouts (html lang="de" and lang="en") need a 404 page outside both layouts.
    globalNotFound: true,
  },
  images: {
    // AVIF zuerst (deutlich kleiner als WebP, wichtig für das LCP auf Mobilgeräten), sonst WebP.
    formats: ["image/avif", "image/webp"],
    qualities: [75, 85],
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
