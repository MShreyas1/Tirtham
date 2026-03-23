import pytest


@pytest.mark.asyncio
async def test_register(client):
    resp = await client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "displayName": "Test User",
        "password": "secret123",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "accessToken" in data
    assert data["user"]["email"] == "test@example.com"
    assert data["user"]["displayName"] == "Test User"


@pytest.mark.asyncio
async def test_register_duplicate(client):
    payload = {"email": "dup@example.com", "displayName": "Dup", "password": "pw"}
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_login(client):
    await client.post("/api/v1/auth/register", json={
        "email": "login@example.com", "displayName": "Login User", "password": "pw123",
    })
    resp = await client.post("/api/v1/auth/login", json={
        "email": "login@example.com", "password": "pw123",
    })
    assert resp.status_code == 200
    assert "accessToken" in resp.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/register", json={
        "email": "bad@example.com", "displayName": "Bad", "password": "correct",
    })
    resp = await client.post("/api/v1/auth/login", json={
        "email": "bad@example.com", "password": "wrong",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me(client):
    reg = await client.post("/api/v1/auth/register", json={
        "email": "me@example.com", "displayName": "Me User", "password": "pw",
    })
    token = reg.json()["accessToken"]
    resp = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "me@example.com"
