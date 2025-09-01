import os
os.environ.setdefault("FIXED_OTP","123456")

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_flow_request_and_verify_otp(monkeypatch):
    # Request OTP
    r = client.post("/auth/request-otp", json={"email":"test@example.com"})
    assert r.status_code == 200
    # Verify OTP with fixed code
    r = client.post("/auth/verify-otp", json={"email":"test@example.com","otp":"123456"})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data and "refresh_token" in data
