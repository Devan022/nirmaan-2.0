import Link from 'next/link';

import { cn } from '@/lib/utils';

export type NavigationItem = { href: string; label: string; active?: boolean };

export function AppSidebar({
  items,
  organization,
  project,
}: {
  items: NavigationItem[];
  organization: string;
  project?: string;
}) {
  return (
    <aside className="hidden w-64 shrink-0 border-r border-border bg-surface lg:block">
      <div className="border-b border-border px-5 py-5">
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-blue-700">NIRMAAN</p>
        <p className="mt-1 truncate font-semibold text-navy-900">{organization}</p>
        {project ? (
          <p className="mt-0.5 truncate text-xs text-muted-foreground">{project}</p>
        ) : null}
      </div>
      <nav aria-label="Project navigation" className="p-3">
        <ul className="space-y-1">
          {items.map((item) => (
            <li key={item.href}>
              <Link
                aria-current={item.active ? 'page' : undefined}
                className={cn(
                  'block rounded-md px-3 py-2 text-sm transition-colors',
                  item.active
                    ? 'bg-navy-50 font-medium text-navy-900'
                    : 'text-muted-foreground hover:bg-muted hover:text-navy-900',
                )}
                href={item.href}
              >
                {item.label}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  );
}

export function Breadcrumbs({ items }: { items: Array<{ label: string; href?: string }> }) {
  return (
    <nav aria-label="Breadcrumb">
      <ol className="flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
        {items.map((item, index) => (
          <li className="flex items-center gap-2" key={`${item.label}-${index}`}>
            {index > 0 ? <span aria-hidden="true">/</span> : null}
            {item.href ? (
              <Link className="hover:text-navy-900 hover:underline" href={item.href}>
                {item.label}
              </Link>
            ) : (
              <span aria-current="page" className="font-medium text-navy-900">
                {item.label}
              </span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}

export function DropdownMenu({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <details className="relative">
      <summary className="inline-flex h-9 list-none items-center rounded-md border border-border bg-surface px-3 text-sm font-medium text-navy-900 shadow-sm hover:bg-muted [&::-webkit-details-marker]:hidden">
        {label}
      </summary>
      <div className="absolute right-0 z-20 mt-2 w-52 rounded-md border border-border bg-surface p-1 shadow-surface-lg">
        {children}
      </div>
    </details>
  );
}

export function DropdownItem({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <Link
      className="block rounded-sm px-3 py-2 text-sm text-navy-900 hover:bg-muted focus:bg-muted"
      href={href}
    >
      {children}
    </Link>
  );
}
