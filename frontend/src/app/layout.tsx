import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import Sidebar from "@/components/Sidebar";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "Outreach Agent | Revenue Intelligence Dashboard",
  description:
    "Automated lead discovery, enrichment, scoring, and outreach management system.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable}`}>
        <div className="app-layout">
          <Sidebar />
          {children}
        </div>
      </body>
    </html>
  );
}
