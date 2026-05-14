import type { Metadata } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import "./globals.css";
import { QueryProvider } from "@/providers/query-provider";

export const metadata: Metadata = {
  title: "PitchPilot AI | The Future of Freelancing",
  description: "AI-powered business operating system for freelancers and agencies.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${GeistSans.variable} ${GeistMono.variable} dark`}>
      <body className="antialiased selection:bg-primary/30 selection:text-primary">
        <QueryProvider>
          {children}
        </QueryProvider>
      </body>
    </html>
  );
}
