from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from app.db.database import get_db
from app.schemas.schemas import GrantCreate, GrantResponse, GrantStatusResponse
from app.services import grant_service

router = APIRouter(prefix="/grants", tags=["grants"])

@router.post("", response_model=GrantResponse, status_code=status.HTTP_201_CREATED)
async def create_grant_route(grant_in: GrantCreate, db: AsyncSession = Depends(get_db)):
    return await grant_service.create_grant(grant_in, db)

@router.get("", response_model=List[GrantResponse])
async def list_grants_route(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    return await grant_service.get_all_grants(skip, limit, db)

@router.get("/{grant_id}", response_model=GrantResponse)
async def get_grant_route(grant_id: UUID, db: AsyncSession = Depends(get_db)):
    return await grant_service.get_grant_by_id(grant_id, db)

@router.delete("/{grant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_grant_route(grant_id: UUID, creator_id: UUID = Query(...), db: AsyncSession = Depends(get_db)):
    await grant_service.revoke_grant(grant_id, creator_id, db)
    return

@router.get("/{grant_id}/check", response_model=GrantStatusResponse)
async def check_grant_status_route(grant_id: UUID, db: AsyncSession = Depends(get_db)):
    grant = await grant_service.get_grant_by_id(grant_id, db)
    now = grant_service.get_current_time()
    
    is_active = grant.revoked_at is None and grant.expires_at > now
    
    return GrantStatusResponse(
        active=is_active,
        permission=grant.permission if is_active else None
    )
