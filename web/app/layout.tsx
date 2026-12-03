import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "Persona Studio",
  description: "试聊页：和小澄语音对话",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
