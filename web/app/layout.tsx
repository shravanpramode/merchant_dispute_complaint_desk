import type { Metadata } from "next";
import { DM_Mono, Funnel_Display, Funnel_Sans } from "next/font/google";
import "./globals.css";

// Brand type: Funnel Display for headings, Funnel Sans for body, DM Mono for case IDs, amounts and dates.
const display = Funnel_Display({ variable: "--font-funnel-display", subsets: ["latin", "latin-ext"] });
const sans = Funnel_Sans({ variable: "--font-funnel-sans", subsets: ["latin", "latin-ext"] });
const mono = DM_Mono({ variable: "--font-dm-mono", subsets: ["latin", "latin-ext"], weight: ["400", "500"] });

export const metadata: Metadata = {
  title: "Fendr: dispute and complaint desk (prototype)",
  description:
    "A prototype desk for a merchant's payment-ops team: UPI, card, net banking, wallet and eNACH disputes, failed payments and mandate complaints in one queue. Synthetic data; no production users.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${sans.variable} ${mono.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col font-sans">{children}</body>
    </html>
  );
}
