# Product Specification

## Product boundary

NIRMAAN is the governed working record for construction projects involving owners, architects, PMCs, contractors, engineers, and external authorities. It records submissions, decisions, evidence, and accountability; it does not itself confer statutory approval, make legal findings, or replace a source authority's official system.

## Core actors and scope

An organization is a tenant and may participate in many projects. A person has one user identity and may represent different organizations or hold different roles in different projects. Project participation is explicit; a global organization role never implicitly grants access to every project.

Initial capabilities are:

- organization, user, project, stakeholder, and project membership administration;
- controlled document registers with immutable version lineage and IFC metadata;
- design change requests (DCRs), configurable review workflows, and recorded human decisions;
- P1/P2/P3 milestone planning, inspection, evidence, and delay/accountability records;
- append-only audit history, notifications, reporting, and read-only AI-assisted retrieval.

## Non-negotiable governance rules

- Uploading a file creates a draft document version; submitting it is a separate, auditable action.
- An approved document version remains identifiable forever, even after a later superseding version is approved.
- Decisions preserve decision maker, role/membership context, decision time, outcome, and rationale. A user cannot decide their own submission unless a future policy explicitly allows a documented exception.
- Authority participation is represented as a platform workflow role only. NIRMAAN must label it as "recorded in NIRMAAN" and never claim an official governmental approval without externally verifiable evidence and a source reference.
- AI can summarize and retrieve permitted information but cannot submit, approve, reject, alter records, assign official responsibility, or create an authoritative project fact.
- Delay attribution is a human-reviewed assessment linked to source evidence; it is not a legal determination or automatic penalty.

## Delivery sequencing

Implement identity/tenant boundaries and audit primitives before product workflows. Add documents and memberships before DCRs; add workflow templates before approval requests; add milestones/evidence before delay analysis. Detailed acceptance criteria and retention periods remain to be approved per domain.
