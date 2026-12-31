import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
os.environ.setdefault("DATABASE_URL", "sqlite:///./test-sme.db")

from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["ok"] is True


def test_candidate_to_payroll_and_deal_to_invoice():
    assert client.post("/api/seed").status_code == 200
    cand = client.post("/api/candidates", json={
        "name": "Loop Candidate", "status": "Offer", "detail": "Coordinator"}).json()
    hired = client.post(f"/api/candidates/{cand['id']}/hire").json()
    assert hired["employee"]["status"] == "Onboarding"
    assert client.get("/api/payroll/run").json()["employees"] >= 1
    deal = client.post("/api/deals", json={
        "name": "Loop deal", "detail": "Northgate", "amount": 1000}).json()
    won = client.post(f"/api/deals/{deal['id']}/win").json()
    assert won["invoice"]["status"] == "Sent"
    actions = [a["action"] for a in client.get("/api/audit").json()]
    assert any("hired" in a for a in actions)


def test_idempotent_hire_and_win_and_status_patch():
    cand = client.post("/api/candidates", json={"name": "Idem Candidate", "status": "Offer"}).json()
    first = client.post(f"/api/candidates/{cand['id']}/hire").json()
    second = client.post(f"/api/candidates/{cand['id']}/hire").json()
    assert second["already_hired"] is True
    assert first["employee"]["id"] == second["employee"]["id"]
    deal = client.post("/api/deals", json={"name": "Idem deal", "amount": 500}).json()
    won = client.post(f"/api/deals/{deal['id']}/win").json()
    again = client.post(f"/api/deals/{deal['id']}/win").json()
    assert again["already_won"] is True and won["invoice"]["id"] == again["invoice"]["id"]
    patched = client.patch(f"/api/invoices/{won['invoice']['id']}", json={"status": "Paid"})
    assert patched.json()["status"] == "Paid"
    assert client.get("/api/widgets").status_code == 404
    assert client.post("/api/payroll/approve").json()["status"] == "Approved"


def test_auth_config_endpoint_is_public():
    r = client.get("/api/auth/config")
    assert r.status_code == 200
    assert r.json()["mode"] in {"oidc", "api-key", "demo"}
    assert "secret" not in r.text.lower()
