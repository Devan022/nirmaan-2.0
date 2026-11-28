'use client';

import { useEffect } from 'react';

import { Button } from '@/components/ui/button';

export default function Error({
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    /* Error reporting is connected when observability is selected. */
  }, []);
  return (
    <main className="grid min-h-screen place-items-center bg-canvas px-5 text-center">
      <div>
        <p className="font-mono text-sm text-danger">Page unavailable</p>
        <h1 className="mt-3 text-3xl font-semibold text-navy-900">We could not load this page.</h1>
        <p className="mt-3 max-w-md text-sm text-muted-foreground">
          No project record has been changed. You can try loading the page again.
        </p>
        <Button className="mt-6" onClick={reset}>
          Try again
        </Button>
      </div>
    </main>
  );
}
