"""Tenant-scoped read helpers; callers never receive an unscoped organization lookup."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import OrganizationMembership, Project


def get_active_membership(
    session: Session, *, organization_id: uuid.UUID, user_id: uuid.UUID
) -> OrganizationMembership | None:
    return session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == user_id,
            OrganizationMembership.status == "active",
            OrganizationMembership.ended_at.is_(None),
        )
    )


def get_project_in_organization(
    session: Session, *, organization_id: uuid.UUID, project_id: uuid.UUID
) -> Project | None:
    return session.scalar(
        select(Project).where(Project.id == project_id, Project.organization_id == organization_id)
    )
