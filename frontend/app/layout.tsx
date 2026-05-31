import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "AI Job Hunter",
  description: "Multi-source job aggregator with AI matching",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-gray-950 text-gray-100 min-h-screen`}>
        <nav className="border-b border-gray-800 px-6 py-4 flex items-center gap-3">
          <span className="text-emerald-400 text-xl">⚡</span>
          <span className="font-semibold text-lg tracking-tight">AI Job Hunter</span>
          <span className="text-xs text-gray-500 ml-2">jobs matched to your profile</span>
        </nav>
        <main className="max-w-5xl mx-auto px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
