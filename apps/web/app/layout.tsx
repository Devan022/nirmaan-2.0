import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: {
    default: 'NIRMAAN | Construction governance, made accountable',
    template: '%s | NIRMAAN',
  },
  description:
    'A governed working record for construction teams, decisions, evidence, and accountability.',
  metadataBase: new URL('https://nirmaan.example'),
  openGraph: {
    type: 'website',
    siteName: 'NIRMAAN',
    title: 'NIRMAAN | Construction governance, made accountable',
    description:
      'A governed working record for construction teams, decisions, evidence, and accountability.',
  },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
