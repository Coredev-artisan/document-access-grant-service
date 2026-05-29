import pytest
from datetime import datetime, timezone, timedelta

ALICE_ID = "00000000-0000-0000-0000-000000000001"
BOB_ID = "00000000-0000-0000-0000-000000000002"
CAROL_ID = "00000000-0000-0000-0000-000000000003"
Q1_REPORT_ID = "11111111-1111-1111-1111-111111111111"
ROADMAP_ID = "11111111-1111-1111-1111-111111111112"
BUDGET_ID = "11111111-1111-1111-1111-111111111113"

@pytest.mark.asyncio
async def test_create_grant(async_client):
    expires_at = (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
    response = await async_client.post(
        "/grants",
        json={
            "document_id": Q1_REPORT_ID,
            "grantee_id": BOB_ID,
            "creator_id": ALICE_ID,
            "permission": "view",
            "expires_at": expires_at
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["permission"] == "view"
    assert data["grantee_id"] == BOB_ID
    
    # Check status
    grant_id = data["id"]
    status_response = await async_client.get(f"/grants/{grant_id}/check")
    assert status_response.status_code == 200
    assert status_response.json() == {"active": True, "permission": "view"}

@pytest.mark.asyncio
async def test_create_grant_expiry_rule(async_client):
    expires_at = (datetime.now(timezone.utc) + timedelta(seconds=30)).isoformat()
    response = await async_client.post(
        "/grants",
        json={
            "document_id": ROADMAP_ID,
            "grantee_id": BOB_ID,
            "creator_id": ALICE_ID,
            "permission": "edit",
            "expires_at": expires_at
        }
    )
    assert response.status_code == 400
    assert "at least 1 minute" in response.json()["detail"]

@pytest.mark.asyncio
async def test_duplicate_active_grant_rule(async_client):
    expires_at = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    payload = {
        "document_id": BUDGET_ID,
        "grantee_id": CAROL_ID,
        "creator_id": ALICE_ID,
        "permission": "admin",
        "expires_at": expires_at
    }
    
    # First grant
    res1 = await async_client.post("/grants", json=payload)
    assert res1.status_code == 201
    
    # Second grant (should fail)
    res2 = await async_client.post("/grants", json=payload)
    assert res2.status_code == 409
    assert "active grant already exists" in res2.json()["detail"]

@pytest.mark.asyncio
async def test_revoke_grant_success_and_rules(async_client):
    expires_at = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    payload = {
        "document_id": Q1_REPORT_ID,
        "grantee_id": CAROL_ID,
        "creator_id": BOB_ID,
        "permission": "edit",
        "expires_at": expires_at
    }
    
    create_res = await async_client.post("/grants", json=payload)
    assert create_res.status_code == 201
    grant_id = create_res.json()["id"]
    
    # Revoke by non-creator (should fail)
    revoke_res_fail = await async_client.delete(f"/grants/{grant_id}?creator_id={ALICE_ID}")
    assert revoke_res_fail.status_code == 403
    
    # Revoke by creator (should succeed)
    revoke_res = await async_client.delete(f"/grants/{grant_id}?creator_id={BOB_ID}")
    assert revoke_res.status_code == 204
    
    # Check status (should be inactive)
    status_res = await async_client.get(f"/grants/{grant_id}/check")
    assert status_res.status_code == 200
    assert status_res.json() == {"active": False, "permission": None}
    
    # Revoke again (should fail)
    revoke_res_again = await async_client.delete(f"/grants/{grant_id}?creator_id={BOB_ID}")
    assert revoke_res_again.status_code == 400
    assert "already revoked" in revoke_res_again.json()["detail"]
