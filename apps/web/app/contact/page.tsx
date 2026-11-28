import type { Metadata } from 'next';

import { ContactForm } from '@/components/marketing/forms';
import { PublicShell } from '@/components/marketing/public-shell';
import { PageHero } from '@/components/marketing/section';

export const metadata: Metadata = { title: 'Contact' };

export default function ContactPage() {
  return (
    <PublicShell>
      <PageHero
        description="Tell us about the project records and decision paths you need to make visible. This preview includes client-side validation only; delivery setup is pending."
        eyebrow="Contact"
        title="Start with the governance question."
      />
      <section className="mx-auto max-w-3xl px-5 py-14 lg:px-8">
        <div className="rounded-lg border border-border bg-surface p-6 shadow-surface-sm sm:p-8">
          <ContactForm />
        </div>
      </section>
    </PublicShell>
  );
}
