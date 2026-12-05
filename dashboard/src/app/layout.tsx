import type { Metadata, Viewport } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";

import { SiteFooter, SiteHeader } from "@/components/site-chrome";

import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const jetbrains = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_APP_URL ??
      "https://computational-biology-multiomics.vercel.app",
  ),
  title: {
    default: "Multi-Omics Intelligence · LUAD",
    template: "%s · Multi-Omics Intelligence",
  },
  description:
    "A reproducible computational-biology platform for LUAD: bulk RNA-seq, single-cell, multi-omics integration, DepMap dependencies and independent validation.",
  keywords: [
    "computational biology",
    "multi-omics",
    "LUAD",
    "RNA-seq",
    "single-cell",
    "MOFA",
    "DepMap",
    "bioinformatics",
  ],
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "/",
    title: "Multi-Omics Intelligence · LUAD",
    description:
      "Tumour–normal transcriptomics, single-cell localisation, multi-omics factors and DepMap dependencies in lung adenocarcinoma.",
    images: [
      {
        url: "/og.png",
        width: 1200,
        height: 630,
        alt: "Multi-Omics Intelligence — from tumours to mechanisms",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Multi-Omics Intelligence · LUAD",
    description:
      "Tumour–normal transcriptomics, single-cell localisation, multi-omics factors and DepMap dependencies in lung adenocarcinoma.",
    images: ["/og.png"],
  },
};

export const viewport: Viewport = {
  themeColor: [{ media: "(prefers-color-scheme: dark)", color: "#05070d" }],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} ${jetbrains.variable}`}>
      <body>
        <div className="flex min-h-screen flex-col">
          <SiteHeader />
          <main className="flex-1">{children}</main>
          <SiteFooter />
        </div>
      </body>
    </html>
  );
}
