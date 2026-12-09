import hashlib
import hmac
import json
import os

os.environ["WHATSAPP_TOKEN"] = "test_token"
os.environ["WHATSAPP_PHONE_NUMBER_ID"] = "123456789"
os.environ["WHATSAPP_SECRET"] = "test_secret"
os.environ["VERIFY_TOKEN"] = "test_verify_token"

from fastapi.testclient import TestClient  # noqa: E402

from src.server import app  # noqa: E402

client = TestClient(app)


def _sign(body: bytes) -> str:
    return "sha256=" + hmac.new(b"test_secret", body, hashlib.sha256).hexdigest()


class TestHealthEndpoints:
    def test_home(self):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "running"

    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["whatsapp_configured"] is True


class TestWebhookVerification:
    def test_valid_verification(self):
        response = client.get(
            "/webhook",
            params={"hub.mode": "subscribe", "hub.challenge": "12345", "hub.verify_token": "test_verify_token"},
        )
        assert response.status_code == 200
        assert response.text == "12345"

    def test_invalid_token(self):
        response = client.get(
            "/webhook",
            params={"hub.mode": "subscribe", "hub.challenge": "12345", "hub.verify_token": "wrong_token"},
        )
        assert response.status_code == 403

    def test_missing_params(self):
        response = client.get("/webhook")
        assert response.status_code == 403

    def test_missing_challenge(self):
        response = client.get(
            "/webhook",
            params={"hub.mode": "subscribe", "hub.verify_token": "test_verify_token"},
        )
        assert response.status_code == 403


class TestWebhookReceive:
    def test_valid_signature(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "examples", "sample_payload.json"), "rb") as f:
            body = f.read()
        response = client.post(
            "/webhook", content=body,
            headers={"X-Hub-Signature-256": _sign(body), "Content-Type": "application/json"},
        )
        assert response.status_code == 200
        assert response.json() == {"status": "received"}

    def test_invalid_signature(self):
        body = json.dumps({"entry": []}).encode()
        response = client.post("/webhook", content=body, headers={"X-Hub-Signature-256": "sha256=bad"})
        assert response.status_code == 401

    def test_missing_signature(self):
        response = client.post("/webhook", content=b"{}")
        assert response.status_code == 401
