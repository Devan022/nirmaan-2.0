'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';

import { Button } from '@/components/ui/button';

type SessionResponse = {
  user: { displayName: string; email: string };
  onboardingRequired: boolean;
};

function csrfToken() {
  return document.cookie
    .split('; ')
    .find((entry) => entry.startsWith('nirmaan_csrf='))
    ?.split('=')[1];
}

export default function ApplicationHomePage() {
  const router = useRouter();
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [state, setState] = useState<'loading' | 'ready' | 'unauthenticated' | 'error'>('loading');
  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? '/api/v1';

  useEffect(() => {
    fetch(`${apiBaseUrl}/auth/session`, { credentials: 'include' })
      .then(async (response) => {
        if (response.status === 401) {
          setState('unauthenticated');
          return;
        }
        if (!response.ok) throw new Error('Session request failed');
        setSession((await response.json()) as SessionResponse);
        setState('ready');
      })
      .catch(() => setState('error'));
  }, [apiBaseUrl]);

  useEffect(() => {
    if (state === 'unauthenticated') router.replace('/login');
  }, [router, state]);

  async function logout() {
    await fetch(`${apiBaseUrl}/auth/logout`, {
      method: 'POST',
      credentials: 'include',
      headers: { 'X-CSRF-Token': csrfToken() ?? '' },
    });
    router.replace('/');
  }

  if (state === 'loading')
    return <main className="p-8 text-sm text-muted-foreground">Checking your secure session…</main>;
  if (state === 'unauthenticated')
    return <main className="p-8 text-sm text-muted-foreground">Redirecting to login…</main>;
  if (state === 'error' || !session)
    return <main className="p-8 text-sm text-danger">Unable to verify your session.</main>;

  return (
    <main className="mx-auto max-w-3xl p-8">
      <p className="text-sm text-muted-foreground">Signed in as {session.user.email}</p>
      <h1 className="mt-2 text-3xl font-semibold text-navy-900">
        Welcome, {session.user.displayName}
      </h1>
      <p className="mt-4 text-muted-foreground">
        Your identity is verified, but you do not yet have organization or project access. Ask your
        NIRMAAN administrator to send an invitation.
      </p>
      <Button className="mt-6" variant="secondary" onClick={logout}>
        Log out
      </Button>
    </main>
  );
}
