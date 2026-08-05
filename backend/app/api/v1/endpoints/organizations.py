"""
PitchPilot AI — Organization (workspace) Endpoints

Create and manage orgs, memberships, and RBAC for the multi-tenant layer.
"""

import re
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.core.deps import get_current_org, get_current_user, require_org_role
from app.core.serializers import org_member_dict, organization_dict
from app.models.organization import Organization, OrganizationMember, OrganizationRole
from app.models.user import User

router = APIRouter()


class OrganizationCreate(BaseModel):
    name: str
    slug: Optional[str] = None


class MemberInvite(BaseModel):
    email: EmailStr
    role: str = "member"  # owner | admin | member


class MemberRoleUpdate(BaseModel):
    role: str


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "org"


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_org(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_in: OrganizationCreate,
) -> Any:
    """Create an organization; the creator becomes its owner member."""
    slug = org_in.slug or _slugify(org_in.name)

    # Ensure uniqueness of the slug.
    base_slug = slug
    counter = 1
    while True:
        exists = await db.execute(select(Organization).where(Organization.slug == slug))
        if exists.scalar_one_or_none() is None:
            break
        slug = f"{base_slug}-{counter}"
        counter += 1

    org = Organization(
        name=org_in.name,
        slug=slug,
        is_personal=False,
        owner_user_id=current_user.id,
    )
    db.add(org)
    await db.flush()

    member = OrganizationMember(
        organization_id=org.id,
        user_id=current_user.id,
        role=OrganizationRole.OWNER,
    )
    db.add(member)
    await db.commit()
    await db.refresh(org)
    return organization_dict(org)


@router.get("/", response_model=List[Any])
async def list_my_orgs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """List organizations the current user belongs to, with their role."""
    result = await db.execute(
        select(Organization, OrganizationMember.role)
        .join(OrganizationMember, OrganizationMember.organization_id == Organization.id)
        .where(OrganizationMember.user_id == current_user.id)
        .order_by(Organization.created_at.asc())
    )
    return [
        {
            "id": org.id,
            "name": org.name,
            "slug": org.slug,
            "is_personal": org.is_personal,
            "owner_user_id": org.owner_user_id,
            "created_at": org.created_at,
            "my_role": role,
        }
        for org, role in result.all()
    ]


@router.get("/{org_id}")
async def get_org(
    org_id: str,
    org: Organization = Depends(get_current_org),
) -> Any:
    """Get a single organization the user belongs to."""
    if org is None:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization_dict(org)


@router.get("/{org_id}/members", response_model=List[Any])
async def list_members(
    org_id: str,
    db: AsyncSession = Depends(get_db),
    _member: OrganizationMember = Depends(require_org_role()),  # any member
) -> Any:
    result = await db.execute(
        select(OrganizationMember, User)
        .join(User, User.id == OrganizationMember.user_id)
        .where(OrganizationMember.organization_id == org_id)
    )
    return [
        {
            "member_id": m.id,
            "user_id": m.user_id,
            "role": m.role,
            "email": u.email,
            "full_name": u.full_name,
            "created_at": m.created_at,
        }
        for m, u in result.all()
    ]


@router.post("/{org_id}/members", status_code=status.HTTP_201_CREATED)
async def invite_member(
    org_id: str,
    *,
    db: AsyncSession = Depends(get_db),
    _member: OrganizationMember = Depends(
        require_org_role(OrganizationRole.OWNER, OrganizationRole.ADMIN)
    ),
    invite_in: MemberInvite,
) -> Any:
    """Invite a user (by email) into the org. Resolves the user if they exist."""
    try:
        role = OrganizationRole(invite_in.role.lower())
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid role")

    user_res = await db.execute(select(User).where(User.email == invite_in.email))
    user = user_res.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="No account found for that email")

    existing = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user.id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="User is already a member")

    member = OrganizationMember(
        organization_id=org_id,
        user_id=user.id,
        role=role,
    )
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return org_member_dict(member)


@router.patch("/{org_id}/members/{user_id}")
async def update_member_role(
    org_id: str,
    user_id: str,
    *,
    db: AsyncSession = Depends(get_db),
    _owner: OrganizationMember = Depends(require_org_role(OrganizationRole.OWNER)),
    role_in: MemberRoleUpdate,
) -> Any:
    try:
        role = OrganizationRole(role_in.role.lower())
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid role")

    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user_id,
        )
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    member.role = role
    await db.commit()
    await db.refresh(member)
    return org_member_dict(member)


@router.delete("/{org_id}/members/{user_id}", status_code=status.HTTP_200_OK)
async def remove_member(
    org_id: str,
    user_id: str,
    *,
    db: AsyncSession = Depends(get_db),
    _owner: OrganizationMember = Depends(require_org_role(OrganizationRole.OWNER)),
) -> Any:
    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user_id,
        )
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    await db.delete(member)
    await db.commit()
    return {"status": "removed"}