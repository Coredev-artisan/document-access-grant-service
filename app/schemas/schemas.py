from pydantic import BaseModel, ConfigDict, field_validator
from uuid import UUID
from datetime import datetime, timezone
from typing import Optional
from app.models.models import PermissionEnum

class GrantCreate(BaseModel):
    document_id: UUID
    grantee_id: UUID
    creator_id: UUID
    permission: PermissionEnum
    expires_at: datetime

    @field_validator("expires_at", mode="after")
    @classmethod
    def ensure_utc(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v.astimezone(timezone.utc)

class GrantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    document_id: UUID
    grantee_id: UUID
    creator_id: UUID
    permission: PermissionEnum
    created_at: datetime
    expires_at: datetime
    revoked_at: Optional[datetime]

class GrantStatusResponse(BaseModel):
    active: bool
    permission: Optional[PermissionEnum] = None
