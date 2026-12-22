import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import { tokensToCss } from "@/design/tokens";
import Providers from "./providers";
import "@/index.css";

export const metadata: Metadata = {
  title: "adviSU",
  description:
    "adviSU — Sabancı Üniversitesi öğrencileri için resmî müfredat verisine dayalı akademik danışman: mezuniyet denetimi, ders planı ve çakışmasız program.",
  icons: { icon: { url: "/brand/advisu-mark.svg", type: "image/svg+xml" }, apple: "/brand/advisu-icon-180.png" },
};

export const viewport: Viewport = { themeColor: "#081A33", width: "device-width", initialScale: 1, viewportFit: "cover" };

/** Sets the theme before the first paint, so a stored or system theme never flashes. */
const THEME_SCRIPT = `try{var t=localStorage.getItem("advisu-theme");if(t!=="light"&&t!=="dark")t=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";document.documentElement.dataset.theme=t;document.documentElement.style.colorScheme=t}catch(e){}`;

// Display: Bricolage Grotesque. Figures: IBM Plex Mono (tabular, for the degree ledger). Both use
// display=swap, so a blocked CDN degrades to the system stack, never to blank.
const FONTS =
  "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap";

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="tr" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
        {/* Colour, shadow, radius and motion variables come straight from src/design/tokens.json. */}
        <style dangerouslySetInnerHTML={{ __html: tokensToCss() }} />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link href={FONTS} rel="stylesheet" />
      </head>
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
