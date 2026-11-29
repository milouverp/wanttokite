import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "wanttokite — find your next kite trip",
  description: "Compare kitesurf trips and find the right conditions for your next adventure.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
