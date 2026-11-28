import type { Metadata } from 'next';

import { PublicShell } from '@/components/marketing/public-shell';
import { ContentSection, PageHero } from '@/components/marketing/section';

export const metadata: Metadata = { title: 'Solutions' };
const audiences = [
  [
    'Owners',
    'Maintain a clearer record of decisions, milestones, and accountability without collapsing project roles.',
  ],
  [
    'Architects and consultants',
    'Control document lineage and move design changes through visible review paths.',
  ],
  [
    'PMCs and engineers',
    'Coordinate inspection evidence, workflows, and delivery records across participating organizations.',
  ],
  ['Contractors', 'Work from clear submissions, responsibilities, and governed evidence trails.'],
  [
    'Participating authorities',
    'Record platform workflow involvement accurately, without representing statutory approval.',
  ],
];
export default function SolutionsPage() {
  return (
    <PublicShell>
      <PageHero
        description="NIRMAAN adapts to the different responsibilities inside one project without flattening the governance that makes those roles meaningful."
        eyebrow="By project role"
        title="One project record. Different responsibilities."
      />
      <ContentSection>
        <div className="divide-y divide-border rounded-lg border border-border bg-surface shadow-surface-sm">
          {audiences.map(([title, description], index) => (
            <article className="grid gap-3 px-5 py-5 sm:grid-cols-[12rem_1fr]" key={title}>
              <p className="font-mono text-xs text-blue-700">0{index + 1}</p>
              <div>
                <h2 className="font-semibold text-navy-900">{title}</h2>
                <p className="mt-1 text-sm leading-6 text-muted-foreground">{description}</p>
              </div>
            </article>
          ))}
        </div>
      </ContentSection>
    </PublicShell>
  );
}
