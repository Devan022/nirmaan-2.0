from __future__ import annotations

import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import Base
from app.models import Organization, OrganizationMembership, Project, User
from app.tenant_repository import get_active_membership, get_project_in_organization


def session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_tenant_scoped_queries_do_not_disclose_other_organization_resources() -> None:
    db = session()
    first_org = Organization(legal_name="First Ltd", display_name="First")
    second_org = Organization(legal_name="Second Ltd", display_name="Second")
    user = User(email="user@example.test", display_name="User")
    db.add_all([first_org, second_org, user])
    db.flush()
    db.add(OrganizationMembership(organization_id=first_org.id, user_id=user.id))
    project = Project(organization_id=second_org.id, code="SECOND-1", name="Second project")
    db.add(project)
    db.commit()

    assert get_active_membership(db, organization_id=second_org.id, user_id=user.id) is None
    assert (
        get_project_in_organization(db, organization_id=first_org.id, project_id=project.id) is None
    )
    assert (
        get_project_in_organization(db, organization_id=second_org.id, project_id=project.id)
        is not None
    )
    db.close()


def test_membership_and_project_constraints_are_present() -> None:
    assert "organization_memberships" in Base.metadata.tables
    assert "audit_events" in Base.metadata.tables
    membership = Base.metadata.tables["organization_memberships"]
    project = Base.metadata.tables["projects"]
    assert any(
        constraint.name == "uq_organization_membership" for constraint in membership.constraints
    )
    assert any(constraint.name == "uq_projects_org_code" for constraint in project.constraints)


def test_tenant_scope_requires_exact_ids() -> None:
    db = session()
    organization = Organization(legal_name="Scoped Ltd", display_name="Scoped")
    user = User(email="scoped@example.test", display_name="Scoped user")
    db.add_all([organization, user])
    db.flush()
    db.add(OrganizationMembership(organization_id=organization.id, user_id=user.id))
    db.commit()

    assert get_active_membership(db, organization_id=organization.id, user_id=uuid.uuid4()) is None
    db.close()
