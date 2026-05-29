from datetime import datetime, timezone, timedelta
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from app.models.models import Grant
from app.schemas.schemas import GrantCreate
import structlog

logger = structlog.get_logger()

def get_current_time():
    return datetime.now(timezone.utc)

async def create_grant(grant_in: GrantCreate, db: AsyncSession) -> Grant:
    now = get_current_time()
    
    if grant_in.expires_at <= now + timedelta(minutes=1):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expiry must be at least 1 minute in the future."
        )

    stmt = select(Grant).where(
        Grant.document_id == grant_in.document_id,
        Grant.grantee_id == grant_in.grantee_id,
        Grant.revoked_at.is_(None),
        Grant.expires_at > now
    )
    result = await db.execute(stmt)
    existing_active_grant = result.scalars().first()

    if existing_active_grant:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An active grant already exists for this grantee and document."
        )

    db_grant = Grant(
        document_id=grant_in.document_id,
        grantee_id=grant_in.grantee_id,
        creator_id=grant_in.creator_id,
        permission=grant_in.permission,
        expires_at=grant_in.expires_at
    )
    db.add(db_grant)
    
    try:
        await db.commit()
        await db.refresh(db_grant)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document_id, grantee_id, or creator_id. Ensure they exist in the database."
        )
    
    logger.info("grant_created", grant_id=str(db_grant.id))
    return db_grant

async def get_all_grants(skip: int, limit: int, db: AsyncSession):
    stmt = select(Grant).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_grant_by_id(grant_id: UUID, db: AsyncSession) -> Grant:
    stmt = select(Grant).where(Grant.id == grant_id)
    result = await db.execute(stmt)
    grant = result.scalars().first()
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    return grant

async def revoke_grant(grant_id: UUID, creator_id: UUID, db: AsyncSession):
    grant = await get_grant_by_id(grant_id, db)
    now = get_current_time()
    
    if grant.creator_id != creator_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the creator can revoke this grant."
        )
        
    if grant.revoked_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Grant is already revoked."
        )
        
    if grant.expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot revoke an expired grant."
        )

    grant.revoked_at = now
    await db.commit()
    logger.info("grant_revoked", grant_id=str(grant.id))
