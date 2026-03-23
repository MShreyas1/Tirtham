import pytest
from sqlalchemy import text

from pipeline.dedup import normalize_name


async def _setup_user_and_temple(client, db_session, email_suffix=""):
    """Register a user and create a temple, return (token, temple_id)."""
    reg = await client.post("/api/v1/auth/register", json={
        "email": f"reviewer{email_suffix}@example.com",
        "displayName": "Reviewer",
        "password": "pw123",
    })
    token = reg.json()["accessToken"]

    result = await db_session.execute(
        text("""
            INSERT INTO temples (name, state, description, image_url, name_normalized, deity, location, city)
            VALUES (:name, 'Tamil Nadu', 'Test', '', :nn, 'Shiva', 'City', 'City')
            RETURNING id
        """),
        {"name": f"Review Temple {email_suffix}", "nn": normalize_name(f"Review Temple {email_suffix}")},
    )
    await db_session.commit()
    temple_id = str(result.scalar())
    return token, temple_id


@pytest.mark.asyncio
async def test_create_review(client, db_session):
    token, temple_id = await _setup_user_and_temple(client, db_session, "1")
    resp = await client.post(
        f"/api/v1/temples/{temple_id}/reviews",
        json={
            "rating": 5,
            "title": "Great temple",
            "body": "Loved it",
            "crowdLevel": "low",
            "cleanliness": 5,
            "accessibility": 4,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["rating"] == 5
    assert data["title"] == "Great temple"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_review_unauthenticated(client, db_session):
    result = await db_session.execute(
        text("""
            INSERT INTO temples (name, state, description, image_url, name_normalized, deity, location, city)
            VALUES ('Anon Temple', 'Kerala', 'Test', '', 'anon temple', 'Vishnu', 'City', 'City')
            RETURNING id
        """),
    )
    await db_session.commit()
    temple_id = str(result.scalar())

    resp = await client.post(
        f"/api/v1/temples/{temple_id}/reviews",
        json={"rating": 4, "title": "Nice", "body": "Good"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_one_review_per_user_per_temple(client, db_session):
    token, temple_id = await _setup_user_and_temple(client, db_session, "2")
    payload = {"rating": 4, "title": "First", "body": "Ok", "crowdLevel": "moderate", "cleanliness": 3, "accessibility": 3}
    resp1 = await client.post(
        f"/api/v1/temples/{temple_id}/reviews",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp1.status_code == 201

    resp2 = await client.post(
        f"/api/v1/temples/{temple_id}/reviews",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp2.status_code == 409


@pytest.mark.asyncio
async def test_review_updates_temple_rating(client, db_session):
    token, temple_id = await _setup_user_and_temple(client, db_session, "3")
    await client.post(
        f"/api/v1/temples/{temple_id}/reviews",
        json={"rating": 4, "title": "T", "body": "B", "crowdLevel": "low", "cleanliness": 4, "accessibility": 4},
        headers={"Authorization": f"Bearer {token}"},
    )
    temple_resp = await client.get(f"/api/v1/temples/{temple_id}")
    data = temple_resp.json()
    assert data["rating"] == 4.0
    assert data["reviewCount"] == 1


@pytest.mark.asyncio
async def test_feed(client, db_session):
    token, temple_id = await _setup_user_and_temple(client, db_session, "4")
    await client.post(
        f"/api/v1/temples/{temple_id}/reviews",
        json={"rating": 3, "title": "Feed test", "body": "Decent", "crowdLevel": "high", "cleanliness": 3, "accessibility": 3},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp = await client.get("/api/v1/reviews/feed")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert any(r["title"] == "Feed test" for r in data["reviews"])
