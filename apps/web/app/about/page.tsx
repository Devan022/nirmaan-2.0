import type { Metadata } from 'next';
import { ShieldCheck, UsersRound } from 'lucide-react';

import { PublicShell } from '@/components/marketing/public-shell';
import { ContentSection, FeatureTile, PageHero } from '@/components/marketing/section';

export const metadata: Metadata = { title: 'About' };

export default function AboutPage() {
  return (
    <PublicShell>
      <PageHero
        description="NIRMAAN is being designed as the governed working record for complex construction teams and their most consequential project decisions."
        eyebrow="About NIRMAAN"
        title="Better construction records make better project conversations."
      />
      <ContentSection className="grid gap-10 lg:grid-cols-2">
        <div>
          <h2 className="text-3xl font-semibold tracking-[-0.03em] text-navy-900">
            Built around the records that matter.
          </h2>
          <p className="mt-4 text-sm leading-7 text-muted-foreground">
            Projects involve distinct organizations, different responsibilities, and changing
            information. NIRMAAN gives these teams a shared record without pretending their roles
            are the same.
          </p>
          <p className="mt-4 text-sm leading-7 text-muted-foreground">
            It is a project-governance product, not a substitute for a statutory authority or a
            legal determination.
          </p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <FeatureTile
            description="History remains visible rather than silently overwritten."
            icon={<ShieldCheck size={18} />}
            title="Governed by design"
          />
          <FeatureTile
            description="Access and responsibility are evaluated in each project context."
            icon={<UsersRound size={18} />}
            title="Designed for many stakeholders"
          />
        </div>
      </ContentSection>
    </PublicShell>
  );
}
