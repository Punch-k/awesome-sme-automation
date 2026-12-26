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
