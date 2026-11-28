import Image from 'next/image';
import Link from 'next/link';
import {
  ArrowRight,
  Bot,
  CheckCircle2,
  ClipboardCheck,
  FileStack,
  ShieldCheck,
  UsersRound,
} from 'lucide-react';

import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { BarChart, MetricCard } from '@/components/shared/analytics';
import { ContentSection, Eyebrow, FeatureTile } from './section';

const capabilities = [
  {
    title: 'Controlled documents',
    description:
      'Keep each register entry, version, submission, and approval history in a clear lineage.',
    icon: <FileStack size={18} />,
  },
  {
    title: 'Governed change',
    description:
      'Move design changes through an explicit request, review, decision, and verification path.',
    icon: <ClipboardCheck size={18} />,
  },
  {
    title: 'Evidence-led delivery',
    description:
      'Link inspections, observations, and milestones to the records that substantiate them.',
    icon: <CheckCircle2 size={18} />,
  },
  {
    title: 'Accountable collaboration',
    description: 'Give each project participant only the role and project context they need.',
    icon: <UsersRound size={18} />,
  },
];

export function HomePage() {
  return (
    <>
      <section className="overflow-hidden border-b border-border bg-surface">
        <div className="mx-auto grid max-w-7xl gap-10 px-5 py-14 sm:py-18 lg:grid-cols-[0.9fr_1.1fr] lg:items-center lg:px-8 lg:py-20">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-blue-700">
              Construction governance platform
            </p>
            <h1 className="mt-4 max-w-xl text-4xl font-semibold tracking-[-0.045em] text-navy-900 sm:text-5xl lg:text-6xl">
              Build with a record every stakeholder can trust.
            </h1>
            <p className="mt-5 max-w-lg text-base leading-7 text-muted-foreground sm:text-lg">
              NIRMAAN brings document control, decisions, evidence, milestones, and accountability
              into one governed working record.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Button asChild size="lg">
                <Link href="/register">
                  Request access <ArrowRight size={16} />
                </Link>
              </Button>
              <Button asChild size="lg" variant="secondary">
                <Link href="/how-it-works">See how it works</Link>
              </Button>
            </div>
            <p className="mt-5 text-xs text-muted-foreground">
              Designed for owners, architects, PMCs, contractors, engineers, and participating
              authorities.
            </p>
          </div>
          <div className="relative min-h-[24rem] overflow-hidden rounded-lg border border-border bg-navy-900 shadow-surface-lg">
            <Image
              alt="Construction professionals reviewing plans in a site office"
              className="object-cover opacity-95"
              fill
              priority
              sizes="(min-width: 1024px) 55vw, 100vw"
              src="/images/construction-governance-hero.png"
            />
            <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-navy-900/75 to-transparent p-5">
              <Badge variant="info">Governed coordination</Badge>
              <p className="mt-3 max-w-sm text-sm leading-6 text-white">
                One traceable route from a working draft to a recorded human decision.
              </p>
            </div>
          </div>
        </div>
      </section>

      <ContentSection className="grid gap-10 lg:grid-cols-[0.75fr_1.25fr]">
        <div>
          <Eyebrow>The governance gap</Eyebrow>
          <h2 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
            Construction moves fast. Its record often does not.
          </h2>
        </div>
        <div className="grid gap-4 sm:grid-cols-3">
          <p className="rounded-md border-l-2 border-blue-600 bg-surface p-4 text-sm leading-6 text-muted-foreground">
            Versions travel across inboxes and shared folders, obscuring which drawing is current.
          </p>
          <p className="rounded-md border-l-2 border-blue-600 bg-surface p-4 text-sm leading-6 text-muted-foreground">
            Decisions are separated from the reasons, reviewers, and evidence that support them.
          </p>
          <p className="rounded-md border-l-2 border-blue-600 bg-surface p-4 text-sm leading-6 text-muted-foreground">
            Delays are discussed after the fact, without a consistent, evidence-led account.
          </p>
        </div>
      </ContentSection>

      <section className="border-y border-border bg-navy-900 text-white">
        <ContentSection className="grid gap-10 py-14 lg:grid-cols-[0.8fr_1.2fr]">
          <div>
            <Eyebrow>One working record</Eyebrow>
            <h2 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-white">
              Clear states. Clear ownership. Clear history.
            </h2>
            <p className="mt-4 max-w-lg text-sm leading-6 text-slate-300">
              NIRMAAN is designed around formal transitions: upload, submit, review, decide,
              inspect, and verify. Each critical action has context.
            </p>
          </div>
          <div className="grid gap-px overflow-hidden rounded-lg border border-slate-700 bg-slate-700 sm:grid-cols-2">
            {[
              'Document versions remain historically identifiable.',
              'Approval decisions retain the actor, time, and rationale.',
              'Evidence is linked to inspections and observed project facts.',
              'Authority-related status is recorded without representing official approval.',
            ].map((item) => (
              <div className="bg-navy-900 p-5 text-sm leading-6 text-slate-200" key={item}>
                <ShieldCheck className="mb-3 text-blue-300" size={18} />
                {item}
              </div>
            ))}
          </div>
        </ContentSection>
      </section>

      <ContentSection>
        <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
          <div>
            <Eyebrow>Platform capabilities</Eyebrow>
            <h2 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
              Purposeful tools for governed delivery.
            </h2>
          </div>
          <Link
            className="inline-flex items-center gap-2 text-sm font-medium text-blue-700 hover:underline"
            href="/features"
          >
            Explore features <ArrowRight size={16} />
          </Link>
        </div>
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {capabilities.map((capability) => (
            <FeatureTile {...capability} key={capability.title} />
          ))}
        </div>
      </ContentSection>

      <section className="border-y border-border bg-muted">
        <ContentSection>
          <Eyebrow>Construction lifecycle</Eyebrow>
          <h2 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
            Keep the handoffs visible from design through closeout.
          </h2>
          <ol className="mt-8 grid gap-4 md:grid-cols-4">
            {[
              [
                '01',
                'Establish',
                'Set up organizations, projects, stakeholders, and role-specific access.',
              ],
              [
                '02',
                'Control',
                'Register documents and preserve every version and submission state.',
              ],
              ['03', 'Decide', 'Run changes and approvals through configured human workflows.'],
              [
                '04',
                'Evidence',
                'Record milestones, inspections, and accountable project history.',
              ],
            ].map(([number, title, description]) => (
              <li className="rounded-lg border border-border bg-surface p-5" key={number}>
                <p className="font-mono text-xs text-blue-700">{number}</p>
                <h3 className="mt-4 font-semibold text-navy-900">{title}</h3>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">{description}</p>
              </li>
            ))}
          </ol>
        </ContentSection>
      </section>

      <ContentSection className="grid gap-10 lg:grid-cols-[1fr_0.85fr]">
        <div>
          <Eyebrow>Operational clarity</Eyebrow>
          <h2 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
            A shared project view without erasing role boundaries.
          </h2>
          <p className="mt-4 max-w-xl text-sm leading-6 text-muted-foreground">
            A user may participate differently across projects. NIRMAAN makes that project-level
            responsibility visible while keeping authorization on the server—not in the browser.
          </p>
          <div className="mt-7 grid gap-4 sm:grid-cols-3">
            <MetricCard detail="Version lineage" label="Documents" value="Controlled" />
            <MetricCard detail="Human decisions" label="Workflows" value="Recorded" />
            <MetricCard detail="Cited observations" label="Evidence" value="Linked" />
          </div>
        </div>
        <div className="rounded-lg border border-border bg-surface p-6 shadow-surface-sm">
          <p className="text-sm font-semibold text-navy-900">Governance activity, by record type</p>
          <p className="mt-1 text-xs text-muted-foreground">
            Illustrative component preview — not project data.
          </p>
          <div className="mt-7">
            <BarChart
              label="Illustrative governance activity"
              data={[
                { label: 'Documents', value: 72 },
                { label: 'Workflows', value: 48 },
                { label: 'Evidence', value: 36 },
                { label: 'Milestones', value: 24 },
              ]}
            />
          </div>
        </div>
      </ContentSection>

      <section className="border-y border-border bg-surface">
        <ContentSection className="grid gap-8 lg:grid-cols-2">
          <div>
            <Eyebrow>Audit and accountability</Eyebrow>
            <h2 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
              A record built to explain how a decision was reached.
            </h2>
            <p className="mt-4 text-sm leading-6 text-muted-foreground">
              Governance history is append-only. Corrections supersede earlier records rather than
              rewriting them silently.
            </p>
          </div>
          <div className="rounded-lg border border-border bg-canvas p-5">
            <div className="space-y-4 border-l border-blue-600 pl-5 text-sm">
              <div>
                <p className="font-medium text-navy-900">Submission recorded</p>
                <p className="mt-1 text-muted-foreground">
                  Version and workflow context are retained together.
                </p>
              </div>
              <div>
                <p className="font-medium text-navy-900">Decision captured</p>
                <p className="mt-1 text-muted-foreground">
                  Who decided, when, and why stays with the decision.
                </p>
              </div>
              <div>
                <p className="font-medium text-navy-900">Evidence linked</p>
                <p className="mt-1 text-muted-foreground">
                  Inspections and delay assessments point back to source records.
                </p>
              </div>
            </div>
          </div>
        </ContentSection>
      </section>

      <ContentSection className="grid gap-8 lg:grid-cols-[0.8fr_1.2fr]">
        <div>
          <Eyebrow>AI, within the rules</Eyebrow>
          <h2 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-navy-900">
            Find context faster. Keep people accountable.
          </h2>
        </div>
        <div className="rounded-lg border border-blue-100 bg-blue-50 p-6">
          <Bot className="text-blue-700" size={22} />
          <p className="mt-4 text-sm leading-6 text-navy-900">
            NIRMAAN AI is designed to retrieve only information the requester may access, cite its
            sources, and remain non-authoritative. It cannot approve, reject, alter, or create
            official project records.
          </p>
        </div>
      </ContentSection>

      <section className="bg-navy-900">
        <ContentSection className="flex flex-col items-start justify-between gap-6 py-14 text-white sm:flex-row sm:items-end">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-blue-300">
              Start deliberately
            </p>
            <h2 className="mt-3 max-w-xl text-3xl font-semibold tracking-[-0.03em]">
              Bring governance into the way your project already works.
            </h2>
          </div>
          <Button asChild size="lg">
            <Link className="bg-white text-navy-900 hover:bg-navy-50" href="/contact">
              Talk to the team <ArrowRight size={16} />
            </Link>
          </Button>
        </ContentSection>
      </section>
    </>
  );
}
