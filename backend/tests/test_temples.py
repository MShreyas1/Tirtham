import pytest
from sqlalchemy import text


async def _create_temple(db_session, name="Test Temple", state="Tamil Nadu"):
    """Insert a temple directly for test setup."""
    from pipeline.dedup import normalize_name
    result = await db_session.execute(
        text("""
            INSERT INTO temples (name, state, description, image_url, name_normalized, deity, location, city)
            VALUES (:name, :state, 'A test temple.', '', :name_normalized, 'Lord Shiva', :state, :state)
            RETURNING id
        """),
        {
            "name": name,
            "state": state,
            "name_normalized": normalize_name(name),
        },
    )
    await db_session.commit()
    return str(result.scalar())


@pytest.mark.asyncio
async def test_list_temples_empty(client):
    resp = await client.get("/api/v1/temples")
    assert resp.status_code == 200
    data = resp.json()
    assert "temples" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_list_temples(client, db_session):
    await _create_temple(db_session, "Shiva Temple")
    resp = await client.get("/api/v1/temples")
    assert resp.status_code == 200
    temples = resp.json()["temples"]
    assert any(t["name"] == "Shiva Temple" for t in temples)


@pytest.mark.asyncio
async def test_search_temples(client, db_session):
    await _create_temple(db_session, "Meenakshi Temple", "Tamil Nadu")
    resp = await client.get("/api/v1/temples?q=meenakshi")
    assert resp.status_code == 200
    temples = resp.json()["temples"]
    assert any("meenakshi" in t["name"].lower() for t in temples)


@pytest.mark.asyncio
async def test_get_temple(client, db_session):
    temple_id = await _create_temple(db_session, "Detail Temple")
    resp = await client.get(f"/api/v1/temples/{temple_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Detail Temple"
    assert "imageUrl" in data
    assert "reviewCount" in data


@pytest.mark.asyncio
async def test_get_temple_not_found(client):
    resp = await client.get("/api/v1/temples/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_camel_case_response(client, db_session):
    """Ensure API returns camelCase keys matching TypeScript Temple interface."""
    temple_id = await _create_temple(db_session, "CamelCase Temple")
    resp = await client.get(f"/api/v1/temples/{temple_id}")
    data = resp.json()
    # All these keys must be camelCase, not snake_case
    assert "imageUrl" in data
    assert "reviewCount" in data
    assert "image_url" not in data
    assert "review_count" not in data
