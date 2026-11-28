import Link from 'next/link';

import { BrandMark } from './public-header';

const links = [
  { href: '/about', label: 'About' },
  { href: '/features', label: 'Features' },
  { href: '/solutions', label: 'Solutions' },
  { href: '/how-it-works', label: 'How it works' },
  { href: '/contact', label: 'Contact' },
];

export function PublicFooter() {
  return (
    <footer className="border-t border-border bg-surface">
      <div className="mx-auto grid max-w-7xl gap-8 px-5 py-10 sm:grid-cols-2 lg:grid-cols-[1.5fr_1fr_1fr] lg:px-8">
        <div>
          <BrandMark />
          <p className="mt-3 max-w-sm text-sm leading-6 text-muted-foreground">
            A governed working record for construction projects, from document control to
            accountable decisions.
          </p>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-navy-900">Explore</p>
          <ul className="mt-3 space-y-2">
            {links.map((link) => (
              <li key={link.href}>
                <Link
                  className="text-sm text-muted-foreground hover:text-navy-900"
                  href={link.href}
                >
                  {link.label}
                </Link>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-navy-900">
            Governance
          </p>
          <p className="mt-3 text-sm leading-6 text-muted-foreground">
            NIRMAAN records project decisions and evidence. It does not represent statutory or
            government approval.
          </p>
        </div>
      </div>
      <div className="border-t border-border px-5 py-4 text-center text-xs text-muted-foreground">
        © {new Date().getFullYear()} NIRMAAN. Product information is subject to implementation
        scope.
      </div>
    </footer>
  );
}
