from fastapi.testclient import TestClient

from app.auth.jwt import create_access_token
from app.main import app

client = TestClient(app)


def test_auth_me_requires_cookie():
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_auth_me_with_valid_cookie():
    token = create_access_token(
        {
            "sub": "test@example.com",
            "email": "test@example.com",
            "name": "Test User",
            "picture": None,
        }
    )

    response = client.get("/auth/me", cookies={"access_token": token})

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "test@example.com"
    assert body["name"] == "Test User"


def test_auth_google_redirects_to_google():
    response = client.get("/auth/google", follow_redirects=False)

    assert response.status_code in (302, 307)
    location = response.headers["location"]
    assert "accounts.google.com" in location
    assert "client_id" in location
    assert "redirect_uri" in location


def test_auth_logout_clears_cookie():
    response = client.post("/auth/logout", follow_redirects=False)

    assert response.status_code == 303
    set_cookie = response.headers.get("set-cookie", "")
    assert "access_token" in set_cookie
    assert "Max-Age=0" in set_cookie
