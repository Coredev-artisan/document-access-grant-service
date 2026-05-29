import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime, timezone, timedelta
from uuid import uuid4
from fastapi import HTTPException

from app.schemas.schemas import GrantCreate
from app.models.models import Grant, PermissionEnum
from app.services.grant_service import create_grant, revoke_grant

@pytest.mark.asyncio
async def test_expiration_validation_unit():
    db = AsyncMock()
    now = datetime.now(timezone.utc)
    # Expiry < 1 minute in the future
    expires_at = now + timedelta(seconds=30)
    
    grant_in = GrantCreate(
        document_id=uuid4(),
        grantee_id=uuid4(),
        creator_id=uuid4(),
        permission=PermissionEnum.view,
        expires_at=expires_at
    )
    
    with pytest.raises(HTTPException) as exc:
        await create_grant(grant_in, db)
    
    assert exc.value.status_code == 400
    assert "Expiry must be at least 1 minute" in exc.value.detail

@pytest.mark.asyncio
async def test_duplicate_active_grant_prevention_unit():
    db = AsyncMock()
    # Mock db.execute().scalars().first() to return an existing grant
    mock_result = MagicMock()
    mock_result.scalars().first.return_value = Grant()
    db.execute.return_value = mock_result
    
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    grant_in = GrantCreate(
        document_id=uuid4(),
        grantee_id=uuid4(),
        creator_id=uuid4(),
        permission=PermissionEnum.edit,
        expires_at=expires_at
    )
    
    with pytest.raises(HTTPException) as exc:
        await create_grant(grant_in, db)
        
    assert exc.value.status_code == 409
    assert "An active grant already exists" in exc.value.detail

@pytest.mark.asyncio
async def test_revoke_authorization_unit():
    db = AsyncMock()
    
    grant_id = uuid4()
    creator_id = uuid4()
    other_user_id = uuid4()
    
    # Existing grant created by creator_id
    existing_grant = Grant(
        id=grant_id,
        creator_id=creator_id,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        revoked_at=None
    )
    
    # Mock db.execute().scalars().first() to return the existing grant
    mock_result = MagicMock()
    mock_result.scalars().first.return_value = existing_grant
    db.execute.return_value = mock_result
    
    # Try revoking by other_user_id
    with pytest.raises(HTTPException) as exc:
        await revoke_grant(grant_id, other_user_id, db)
        
    assert exc.value.status_code == 403
    assert "Only the creator can revoke" in exc.value.detail
    
    # Try revoking by creator_id (should succeed, no exception)
    await revoke_grant(grant_id, creator_id, db)
    assert existing_grant.revoked_at is not None
