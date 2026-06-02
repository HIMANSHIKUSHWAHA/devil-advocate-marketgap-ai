import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: "Devil's Advocate AI — Adversarial Market Strategist",
  description: "An adversarial multi-agent AI that stress-tests startup and local business ideas before the market does.",
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
