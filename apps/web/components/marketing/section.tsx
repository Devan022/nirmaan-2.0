import Link from 'next/link';
import { ArrowRight } from 'lucide-react';

import { cn } from '@/lib/utils';

export function Eyebrow({ children }: { children: React.ReactNode }) {
  return (
    <p className="text-xs font-semibold uppercase tracking-[0.16em] text-blue-700">{children}</p>
  );
}

export function PageHero({
  eyebrow,
  title,
  description,
  action,
}: {
  eyebrow: string;
  title: string;
  description: string;
  action?: { href: string; label: string };
}) {
  return (
    <section className="border-b border-border bg-surface">
      <div className="mx-auto max-w-7xl px-5 py-16 sm:py-20 lg:px-8 lg:py-24">
        <Eyebrow>{eyebrow}</Eyebrow>
        <h1 className="mt-4 max-w-3xl text-4xl font-semibold tracking-[-0.035em] text-navy-900 sm:text-5xl">
          {title}
        </h1>
        <p className="mt-5 max-w-2xl text-base leading-7 text-muted-foreground sm:text-lg">
          {description}
        </p>
        {action ? (
          <Link
            className="mt-7 inline-flex items-center gap-2 rounded-md bg-navy-900 px-4 py-2.5 text-sm font-medium text-white hover:bg-navy-700"
            href={action.href}
          >
            {action.label}
            <ArrowRight size={16} />
          </Link>
        ) : null}
      </div>
    </section>
  );
}

export function ContentSection({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section className={cn('mx-auto max-w-7xl px-5 py-14 sm:py-16 lg:px-8 lg:py-20', className)}>
      {children}
    </section>
  );
}

export function FeatureTile({
  title,
  description,
  icon,
}: {
  title: string;
  description: string;
  icon: React.ReactNode;
}) {
  return (
    <article className="rounded-lg border border-border bg-surface p-5 shadow-surface-sm">
      <div className="grid size-9 place-items-center rounded-md bg-navy-50 text-blue-700">
        {icon}
      </div>
      <h2 className="mt-4 font-semibold text-navy-900">{title}</h2>
      <p className="mt-2 text-sm leading-6 text-muted-foreground">{description}</p>
    </article>
  );
}
