from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def register_user(full_name="Test User", email="test@example.com",
                  password="secure-password"):
    response = client.post(
        "/auth/register",
        json={
            "full_name": full_name,
            "email": email,
            "password": password,
        },
    )
    if response.status_code == 409:
        response = client.post(
            "/auth/login",
            json={"email": email, "password": password},
        )
    assert response.status_code == 200
    return response.json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_upload_rejects_non_pdf():
    token = register_user(email="upload@example.com")
    response = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
        headers=auth_headers(token),
    )
    assert response.status_code == 400


def test_missing_document_returns_not_found():
    token = register_user(email="missing-document@example.com")
    response = client.get(
        "/documents/doc_missing",
        headers=auth_headers(token),
    )
    assert response.status_code == 404


def test_missing_conversation_returns_not_found():
    token = register_user(email="missing-conversation@example.com")
    response = client.get(
        "/chat/history/conversation_missing",
        headers=auth_headers(token),
    )
    assert response.status_code == 404


def test_registration_requires_short_password_validation():
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Short Password",
            "email": "short@example.com",
            "password": "short",
        },
    )
    assert response.status_code == 400


def test_login_returns_valid_session():
    email = "login@example.com"
    register_user(email=email)
    response = client.post(
        "/auth/login",
        json={"email": email, "password": "secure-password"},
    )
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_me_requires_bearer_token():
    response = client.get("/auth/me")
    assert response.status_code == 401
