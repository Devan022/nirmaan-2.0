import type { Metadata } from 'next';
import {
  Bell,
  Bot,
  ClipboardCheck,
  FileStack,
  GanttChart,
  ScanSearch,
  ShieldCheck,
  UsersRound,
} from 'lucide-react';

import { PublicShell } from '@/components/marketing/public-shell';
import { ContentSection, FeatureTile, PageHero } from '@/components/marketing/section';

export const metadata: Metadata = { title: 'Features' };
const features = [
  ['Document control', 'Stable document registers and visible version lineage.', FileStack],
  ['Approval workflows', 'Configured human review routes with recorded rationale.', ClipboardCheck],
  ['Milestones and evidence', 'Plan, inspect, and substantiate P1/P2/P3 progress.', GanttChart],
  ['Audit history', 'Append-only activity history for critical governance actions.', ShieldCheck],
  ['Notifications', 'Durable in-app awareness with permission-aware delivery.', Bell],
  ['AI assistance', 'Read-only, cited retrieval within the requester’s access scope.', Bot],
  ['IFC readiness', 'Immutable model files with controlled extraction metadata.', ScanSearch],
  ['Project roles', 'Different responsibilities for the same person across projects.', UsersRound],
] as const;
export default function FeaturesPage() {
  return (
    <PublicShell>
      <PageHero
        action={{ href: '/contact', label: 'Discuss your workflow' }}
        description="A concise platform surface for the decisions, records, and evidence that carry construction delivery forward."
        eyebrow="Platform features"
        title="Everything in its place. Every decision in context."
      />
      <ContentSection>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {features.map(([title, description, Icon]) => (
            <FeatureTile
              description={description}
              icon={<Icon size={18} />}
              key={title}
              title={title}
            />
          ))}
        </div>
      </ContentSection>
    </PublicShell>
  );
}
