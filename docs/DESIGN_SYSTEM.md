# Design System

## Foundation

The web application uses Tailwind CSS and shadcn/ui conventions. Components will be added only as product screens require them.

The public site and future operational UI share the same token layer: light canvas/surface backgrounds, deep navy for primary emphasis, restrained blue for interactive emphasis, and semantic success/warning/danger colors. Tokens are implemented as CSS custom properties in `apps/web/app/globals.css` and mapped in `tailwind.config.ts`.

## Token system

- Typography: system sans stack (`Aptos`, `Segoe UI`, system fallback), 12px utility labels, 14px body/UI base, 16px body emphasis, and 30–60px responsive display scale. Headings use tight tracking; operational pages avoid oversized display text.
- Spacing: Tailwind's 4px-based scale; primary panels use 20px padding and marketing sections use 56–80px responsive vertical rhythm.
- Surface: `canvas`, `surface`, `muted`, and `border` tokens; `navy-900` is the primary action/background token and `blue-600` is the accessible interaction token.
- Shape/elevation: 6px/8px/12px radii and three restrained surface shadows. No decorative gradients or glass cards are required.
- Responsive behavior: mobile-first; compact navigation below `md` (768px), multi-column content at `sm` (640px), dashboard shell/sidebar at `lg` (1024px), and constrained content width at `xl` (1280px).

## Reusable primitives

`components/ui` provides Button, form controls, Badge, Card, DataTable, EmptyState, Skeleton, and InlineAlert. `components/shared` provides navigation, breadcrumbs, menu/overlay surfaces, metric cards, and an accessible data visualization pattern. Public-site components live separately in `components/marketing` and reuse the same tokens and Button/form primitives.

The public routes are `/`, `/about`, `/features`, `/solutions`, `/how-it-works`, `/contact`, `/login`, and `/register`. Public forms validate client-side only until a sanctioned contact or OIDC flow is implemented; they must state this clearly rather than simulating submission or authentication.

## Rules

- Prefer accessible semantic HTML and keyboard-operable shadcn/ui primitives.
- Use design tokens through Tailwind CSS variables; do not scatter arbitrary visual values across feature code.
- Support responsive desktop and field-device workflows from the first implemented screen.
- Record approved typography, color, spacing, status, and data-display tokens here before broad UI implementation.

## Application information architecture

Routes are organization and project scoped. Route guards request server-derived capabilities, but API authorization remains mandatory.

```text
/login
/organizations/[organizationId]/projects
/organizations/[organizationId]/projects/[projectId]/overview
  /documents | /documents/[documentId] | /documents/[documentId]/versions/[versionId]
  /dcrs | /dcrs/[dcrId]
  /workflows | /milestones | /inspections | /evidence
  /delays | /stakeholders | /members | /audit | /reports | /settings
/admin/organizations/[organizationId]/members | /roles | /workflow-templates
```

Use a server-rendered project shell that loads project identity, membership, and capability summary. Feature modules own screens, server actions/loaders, local types, and API clients: `projects`, `documents`, `dcrs`, `workflows`, `milestones`, `inspections`, `delays`, `audit`, `notifications`, `intelligence`, and `admin`. Shared primitives live in `components/ui`; domain-neutral patterns such as `DataTable`, `StatusBadge`, `EvidenceTimeline`, `AuditTimeline`, `PermissionGate`, `FileUpload`, and `WorkflowProgress` live in `components/shared` only after more than one feature needs them.

## Client state and API communication

Use URL state for filters, sort, pagination, and selected project. Server Components fetch initial read models through the API; Client Components hold only interactive state (forms, upload progress, optimistic read markers). Use a small typed fetch client that sends credentials, request IDs, and idempotency keys for mutations; it maps the API error envelope to form and toast errors. Do not duplicate authoritative project data in a global client store.

Client-side forms validate usability with a schema shared only by shape where practical; the API Pydantic schema is authoritative. Mutations invalidate/refetch the affected route segment. Never optimistically display approval, official authority status, or immutable audit success before the server response confirms it.

## Governance-oriented interaction rules

- Display document number, version, lifecycle state, current workflow, and immutable history together; distinguish draft, submitted, approved, and superseded clearly.
- Decision forms require a rationale according to workflow policy and show the actor's current role. They must not offer self-approval or unauthorized choices.
- Delay screens distinguish observed dates from responsibility assessments, show linked evidence/citations, and use neutral terminology such as "responsible party".
- Authority-related status is labeled "recorded in NIRMAAN" unless externally verified evidence is attached.
- AI screens show source citations, scope notice, provider disclaimer, and a non-authoritative label; no approve/reject/action control appears in AI output.
