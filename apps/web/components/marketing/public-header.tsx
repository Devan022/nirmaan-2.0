'use client';

import Link from 'next/link';
import { Menu, X } from 'lucide-react';
import { useState } from 'react';

import { cn } from '@/lib/utils';

const links = [
  { href: '/about', label: 'About' },
  { href: '/features', label: 'Features' },
  { href: '/solutions', label: 'Solutions' },
  { href: '/how-it-works', label: 'How it works' },
  { href: '/contact', label: 'Contact' },
];

export function BrandMark() {
  return (
    <span
      aria-label="NIRMAAN"
      className="inline-flex items-center gap-2 text-sm font-semibold tracking-[0.12em] text-navy-900"
    >
      <span
        aria-hidden="true"
        className="grid size-7 place-items-center rounded-sm bg-navy-900 text-xs text-white"
      >
        N
      </span>
      NIRMAAN
    </span>
  );
}

export function PublicHeader() {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-30 border-b border-border/80 bg-surface/95 backdrop-blur supports-[backdrop-filter]:bg-surface/85">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-5 lg:px-8">
        <Link href="/" onClick={() => setOpen(false)}>
          <BrandMark />
        </Link>
        <nav aria-label="Primary navigation" className="hidden items-center gap-6 md:flex">
          {links.map((link) => (
            <Link
              className="text-sm text-muted-foreground transition-colors hover:text-navy-900"
              href={link.href}
              key={link.href}
            >
              {link.label}
            </Link>
          ))}
        </nav>
        <div className="hidden items-center gap-3 md:flex">
          <Link className="text-sm font-medium text-navy-700 hover:text-navy-900" href="/login">
            Log in
          </Link>
          <Link
            className="rounded-md bg-navy-900 px-3.5 py-2 text-sm font-medium text-white shadow-surface-sm transition-colors hover:bg-navy-700"
            href="/register"
          >
            Request access
          </Link>
        </div>
        <button
          aria-controls="mobile-navigation"
          aria-expanded={open}
          aria-label={open ? 'Close navigation' : 'Open navigation'}
          className="grid size-10 place-items-center rounded-md text-navy-900 hover:bg-muted md:hidden"
          onClick={() => setOpen((current) => !current)}
          type="button"
        >
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>
      <nav
        aria-label="Mobile primary navigation"
        className={cn(
          'border-t border-border bg-surface px-5 pb-5 pt-3 md:hidden',
          open ? 'block' : 'hidden',
        )}
        id="mobile-navigation"
      >
        <div className="grid gap-1">
          {links.map((link) => (
            <Link
              className="rounded-md px-3 py-2.5 text-sm text-navy-900 hover:bg-muted"
              href={link.href}
              key={link.href}
              onClick={() => setOpen(false)}
            >
              {link.label}
            </Link>
          ))}
          <div className="mt-3 grid grid-cols-2 gap-3 border-t border-border pt-4">
            <Link
              className="rounded-md border border-border px-3 py-2 text-center text-sm font-medium text-navy-900"
              href="/login"
              onClick={() => setOpen(false)}
            >
              Log in
            </Link>
            <Link
              className="rounded-md bg-navy-900 px-3 py-2 text-center text-sm font-medium text-white"
              href="/register"
              onClick={() => setOpen(false)}
            >
              Request access
            </Link>
          </div>
        </div>
      </nav>
    </header>
  );
}
