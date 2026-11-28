import type { Metadata } from 'next';

import { PublicShell } from '@/components/marketing/public-shell';
import { ContentSection, PageHero } from '@/components/marketing/section';

export const metadata: Metadata = { title: 'How it works' };
const steps = [
  [
    'Set the project context',
    'Establish organizations, stakeholders, memberships, and project-level responsibilities.',
  ],
  [
    'Create the working record',
    'Register documents, upload a draft, and preserve each submitted version as a distinct record.',
  ],
  [
    'Route human decisions',
    'Use workflow definitions to collect decisions, rationale, and the responsible project role.',
  ],
  [
    'Inspect and substantiate',
    'Connect milestones, observations, evidence, and delay assessments back to their source records.',
  ],
  [
    'Review with confidence',
    'Use audit history and permission-aware assistance to understand the context without rewriting it.',
  ],
];
export default function HowItWorksPage() {
  return (
    <PublicShell>
      <PageHero
        description="NIRMAAN is organized around deliberate transitions—not an undifferentiated activity feed."
        eyebrow="How it works"
        title="A straightforward route from work in progress to governed record."
      />
      <ContentSection>
        <ol className="mx-auto max-w-4xl space-y-0">
          {steps.map(([title, description], index) => (
            <li
              className="grid grid-cols-[3rem_1fr] gap-4 border-l border-border pb-10 last:pb-0"
              key={title}
            >
              <span className="-ml-[1.45rem] grid size-7 place-items-center rounded-full border border-blue-100 bg-blue-50 font-mono text-xs text-blue-700">
                {index + 1}
              </span>
              <div>
                <h2 className="font-semibold text-navy-900">{title}</h2>
                <p className="mt-1 text-sm leading-6 text-muted-foreground">{description}</p>
              </div>
            </li>
          ))}
        </ol>
      </ContentSection>
    </PublicShell>
  );
}
