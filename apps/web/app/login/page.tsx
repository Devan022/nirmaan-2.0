import type { Metadata } from 'next';
import Link from 'next/link';

import { AccessForm } from '@/components/marketing/forms';
import { BrandMark } from '@/components/marketing/public-header';

export const metadata: Metadata = { title: 'Log in' };

export default function LoginPage() {
  return (
    <main className="grid min-h-screen place-items-center bg-canvas px-5 py-10">
      <div className="w-full max-w-md">
        <Link href="/">
          <BrandMark />
        </Link>
        <div className="mt-8 rounded-lg border border-border bg-surface p-6 shadow-surface sm:p-8">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-blue-700">
            Secure access
          </p>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
            Log in to NIRMAAN
          </h1>
          <p className="mt-2 text-sm leading-6 text-muted-foreground">
            Authentication will use the approved identity provider. This page is an accessible
            frontend preview.
          </p>
          <div className="mt-7">
            <AccessForm mode="login" />
          </div>
        </div>
      </div>
    </main>
  );
}
