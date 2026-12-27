import type { Metadata, Viewport } from "next";
import { Ysabeau, Ysabeau_Office } from "next/font/google";
import type { ReactNode } from "react";
import { Bag } from "@/components/bag";
import { Footer } from "@/components/footer";
import { Header } from "@/components/header";
import { StoreProvider } from "@/lib/store";
import "./globals.css";

const display = Ysabeau({ subsets: ["latin"], weight: ["200", "300", "400"], style: ["normal", "italic"], variable: "--font-display" });
const text = Ysabeau_Office({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--font-text" });

const site = process.env.VERCEL_PROJECT_PRODUCTION_URL;

export const metadata: Metadata = {
  metadataBase: new URL(site ? `https://${site}` : "http://localhost:3040"),
  openGraph: { images: ["/room/wide-6.webp"] },
  title: { default: "Ovellé, objects for the home", template: "%s, Ovellé" },
  description: "Candles, stoneware, glass, cushions and throws in earthy, quiet colours. A showcase website by Milinda Senarath.",
};
export const viewport: Viewport = { themeColor: "#ddd5c8" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${text.variable}`}>
      <body>
        <StoreProvider>
          <a className="skip" href="#main">Skip to content</a>
          <Header />
          <main id="main">{children}</main>
          <Footer />
          <Bag />
        </StoreProvider>
      </body>
    </html>
  );
}
