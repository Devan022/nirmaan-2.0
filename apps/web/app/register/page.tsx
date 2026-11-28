import type { Metadata } from 'next';
import Link from 'next/link';

import { AccessForm } from '@/components/marketing/forms';
import { BrandMark } from '@/components/marketing/public-header';

export const metadata: Metadata = { title: 'Request access' };

export default function RegisterPage() {
  return (
    <main className="grid min-h-screen place-items-center bg-canvas px-5 py-10">
      <div className="w-full max-w-md">
        <Link href="/">
          <BrandMark />
        </Link>
        <div className="mt-8 rounded-lg border border-border bg-surface p-6 shadow-surface sm:p-8">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-blue-700">
            Project access
          </p>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
            Request access to NIRMAAN
          </h1>
          <p className="mt-2 text-sm leading-6 text-muted-foreground">
            Access is governed by organization and project membership. This page does not create an
            account yet.
          </p>
          <div className="mt-7">
            <AccessForm mode="register" />
          </div>
        </div>
      </div>
    </main>
  );
}
