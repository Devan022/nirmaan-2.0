import Link from 'next/link';

import { Button } from '@/components/ui/button';

export default function NotFound() {
  return (
    <main className="grid min-h-screen place-items-center bg-canvas px-5 text-center">
      <div>
        <p className="font-mono text-sm text-blue-700">404</p>
        <h1 className="mt-3 text-3xl font-semibold text-navy-900">
          This page is not in the project record.
        </h1>
        <p className="mt-3 max-w-md text-sm text-muted-foreground">
          The address may be incomplete or the page may have moved.
        </p>
        <Button asChild className="mt-6">
          <Link href="/">Return home</Link>
        </Button>
      </div>
    </main>
  );
}
