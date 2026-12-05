"""Security, rate-limiting, fail-closed auth config, CSRF, and HTTP header tests."""

import pytest
from fastapi.testclient import TestClient
from app.main import app, auth_service
from app.services.auth_service import AuthService


def test_production_fails_closed_without_auth_secret(monkeypatch):
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("AUTH_SECRET_KEY", "change-me-to-a-long-random-secret")
    with pytest.raises(RuntimeError):
        AuthService()


def test_otp_rate_limiting_returns_429(monkeypatch):
    auth_service.reset_rate_limits()
    monkeypatch.setenv("ADMIN_WHITELIST_EMAILS", "admin@jalsanket.local")
    with TestClient(app) as client:
        for _ in range(5):
            r = client.post("/api/auth/request-otp", json={"email": "admin@jalsanket.local"})
            assert r.status_code == 200
        blocked = client.post("/api/auth/request-otp", json={"email": "admin@jalsanket.local"})
        assert blocked.status_code == 429
    auth_service.reset_rate_limits()


def test_cookie_csrf_enforcement_and_security_headers(monkeypatch):
    auth_service.reset_rate_limits()
    monkeypatch.setenv("SUPERADMIN_WHITELIST_EMAILS", "super@jalsanket.local")
    with TestClient(app) as client:
        token = auth_service.create_session_token("super@jalsanket.local", role="superadmin")
        client.cookies.set("jalsanket_session", token)
        client.cookies.set("jalsanket_csrf", "csrf-token-xyz")

        # Missing CSRF header with cookie auth -> 403
        bad = client.post(
            "/api/alerts/send",
            json={
                "recipient": "+919876543210",
                "station_id": "darakeswar_arambagh",
                "village": "Arambagh",
                "river": "Darakeswar",
                "level": "watch",
                "language": "en",
                "provider": "mock",
            },
        )
        assert bad.status_code == 403
        assert "csrf" in bad.json()["detail"].lower()

        # Security headers present on HTML/API responses
        res = client.get("/healthz")
        assert res.headers.get("X-Content-Type-Options") == "nosniff"
        assert res.headers.get("X-Frame-Options") == "DENY"
        assert "Content-Security-Policy" in res.headers
