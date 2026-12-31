"""SME Automation API: first vertical slice.

Candidate -> employee -> payroll, and deal -> invoice, on canonical records
with an audit event for every state change. SQLite locally, PostgreSQL in
production via DATABASE_URL.
"""
import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import Column, DateTime, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

import auth as authmod

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./sme.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
Session = sessionmaker(bind=engine)
Base = declarative_base()


class Record(Base):
    """One canonical record table for the first slice.

    Objects: candidate, employee, company, deal, campaign, invoice,
    inventory, work. Custom attributes live in `detail` until each object
    earns its own table. company_id is tenancy from day one.
    """
    __tablename__ = "records"
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, default=1, index=True)
    object_type = Column(String, index=True)
    name = Column(String)
    status = Column(String, default="Open")
    detail = Column(String, default="")
    amount = Column(Float, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, default=1, index=True)
    actor = Column(String, default="owner")
    action = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


Base.metadata.create_all(engine)
app = FastAPI(title="SME Automation API", version="0.1.0")


class RecordIn(BaseModel):
    name: str
    status: str = "Open"
    detail: str = ""
    amount: float = 0


def audit(db, action, principal):
    db.add(AuditEvent(action=action, actor=principal.actor,
                      company_id=principal.company_id))


def principal(authorization=None, x_api_key=None, kind=None, write=False):
    """Resolve identity (Keycloak OIDC / dev JWT / API key / demo), then
    enforce the role permission for this object kind. Every query below
    also filters by principal.company_id, so tenants never see each
    other's records even with a valid token."""
    try:
        p = authmod.get_principal(authorization, x_api_key)
        if kind:
            authmod.require(p, kind, write)
        return p
    except authmod.AuthError as e:
        raise HTTPException(e.status, e.message)


def singular(object_type):
    return {"companies": "company"}.get(object_type, object_type.rstrip("s"))


ALLOWED = {"candidate","employee","company","deal","campaign","invoice","inventory","work"}

def check_type(object_type):
    kind = singular(object_type)
    if kind not in ALLOWED:
        raise HTTPException(404, "unknown object type")
    return kind

def serialize(r):
    return {"id": r.id, "object_type": r.object_type, "name": r.name,
            "status": r.status, "detail": r.detail, "amount": r.amount}


@app.get("/health")
def health():
    return {"ok": True, "service": "sme-automation-api"}


@app.get("/")
def home():
    for candidate in [Path(os.environ.get("STATIC_INDEX", "/app-static/index.html")),
                      Path(__file__).resolve().parents[2] / "app" / "index.html"]:
        if candidate.exists():
            return FileResponse(candidate)
    return {"service": "SME Automation API", "docs": "/docs"}


@app.get("/api/me")
def me(authorization: str | None = Header(default=None),
       x_api_key: str | None = Header(default=None)):
    p = principal(authorization, x_api_key)
    return {"actor": p.actor, "roles": sorted(p.roles),
            "company_id": p.company_id, "auth_mode": p.mode}


@app.get("/api/auth/config")
def auth_config():
    """Public browser-login settings (PKCE public client, no secrets)."""
    return authmod.public_config()


@app.get("/api/audit")
def audit_log(authorization: str | None = Header(default=None),
              x_api_key: str | None = Header(default=None)):
    p = principal(authorization, x_api_key, "audit")
    with Session() as db:
        rows = (db.query(AuditEvent).filter_by(company_id=p.company_id)
                .order_by(AuditEvent.id.desc()).limit(100).all())
        return [{"id": r.id, "actor": r.actor, "action": r.action,
                 "created_at": r.created_at.isoformat()} for r in rows]


@app.get("/api/{object_type}")
def list_records(object_type: str,
                 authorization: str | None = Header(default=None),
                 x_api_key: str | None = Header(default=None)):
    kind = check_type(object_type)
    p = principal(authorization, x_api_key, kind)
    with Session() as db:
        rows = (db.query(Record)
                .filter_by(object_type=kind, company_id=p.company_id)
                .order_by(Record.id.desc()).all())
        return [serialize(r) for r in rows]


SEED = [
    ("candidate", "Aisha Khan", "Interview", "Operations Coordinator", 0),
    ("candidate", "Emily Chen", "Offer", "Bookkeeper", 0),
    ("employee", "Priya Nair", "Active", "Operations Manager", 92000),
    ("employee", "Tom Becker", "Active", "Service Technician", 68000),
    ("company", "Northgate Logistics", "Healthy", "Logistics", 0),
    ("deal", "Northgate annual service contract", "Proposal", "Northgate Logistics", 48000),
    ("campaign", "Spring service reminder", "Live", "Email", 124),
    ("invoice", "Invoice #1001", "Paid", "Northgate Logistics", 12400),
    ("inventory", "All-season tire 235/55R19", "At risk", "Main warehouse", 9),
    ("work", "Approve payroll run", "Open", "Owner", 0),
]


@app.post("/api/seed")
def seed(authorization: str | None = Header(default=None),
         x_api_key: str | None = Header(default=None)):
    p = principal(authorization, x_api_key, "work", write=True)
    with Session() as db:
        if db.query(Record).filter_by(company_id=p.company_id).count():
            return {"seeded": 0, "note": "records already exist"}
        for object_type, name, status, detail, amount in SEED:
            db.add(Record(object_type=object_type, name=name, status=status,
                          detail=detail, amount=amount, company_id=p.company_id))
        audit(db, "Demo workspace seeded", p)
        db.commit()
        return {"seeded": len(SEED)}


@app.post("/api/{object_type}", status_code=201)
def create_record(object_type: str, body: RecordIn,
                  authorization: str | None = Header(default=None),
                  x_api_key: str | None = Header(default=None)):
    kind = check_type(object_type)
    p = principal(authorization, x_api_key, kind, write=True)
    with Session() as db:
        r = Record(object_type=kind, company_id=p.company_id, **body.model_dump())
        db.add(r)
        audit(db, f"{object_type} created: {body.name}", p)
        db.commit()
        return serialize(r)


class StatusIn(BaseModel):
    status: str

@app.patch("/api/{object_type}/{record_id}")
def update_status(object_type: str, record_id: int, body: StatusIn,
                  authorization: str | None = Header(default=None),
                  x_api_key: str | None = Header(default=None)):
    kind = check_type(object_type)
    p = principal(authorization, x_api_key, kind, write=True)
    with Session() as db:
        r = db.get(Record, record_id)
        if not r or r.object_type != kind or r.company_id != p.company_id:
            raise HTTPException(404, "record not found")
        old = r.status
        r.status = body.status
        audit(db, f"{r.object_type} status {old} -> {body.status}: {r.name}", p)
        db.commit()
        return serialize(r)


@app.post("/api/candidates/{record_id}/hire")
def hire_candidate(record_id: int,
                   authorization: str | None = Header(default=None),
                   x_api_key: str | None = Header(default=None)):
    p = principal(authorization, x_api_key, "candidate", write=True)
    with Session() as db:
        c = db.get(Record, record_id)
        if not c or c.object_type != "candidate" or c.company_id != p.company_id:
            raise HTTPException(404, "candidate not found")
        if c.status == "Hired":
            employee = db.query(Record).filter_by(
                object_type="employee", name=c.name, company_id=p.company_id).first()
            work = db.query(Record).filter_by(
                object_type="work", name=f"Onboard {c.name}",
                company_id=p.company_id).first()
            return {"candidate": serialize(c),
                    "employee": serialize(employee) if employee else None,
                    "work": serialize(work) if work else None, "already_hired": True}
        c.status = "Hired"
        employee = Record(object_type="employee", name=c.name, status="Onboarding",
                          detail=c.detail, amount=65000, company_id=p.company_id)
        work = Record(object_type="work", name=f"Onboard {c.name}", status="Open",
                      detail="HR", company_id=p.company_id)
        db.add_all([employee, work])
        audit(db, f"Candidate hired, employee and onboarding created: {c.name}", p)
        db.commit()
        return {"candidate": serialize(c), "employee": serialize(employee), "work": serialize(work)}


@app.post("/api/deals/{record_id}/win")
def win_deal(record_id: int,
             authorization: str | None = Header(default=None),
             x_api_key: str | None = Header(default=None)):
    p = principal(authorization, x_api_key, "deal", write=True)
    with Session() as db:
        d = db.get(Record, record_id)
        if not d or d.object_type != "deal" or d.company_id != p.company_id:
            raise HTTPException(404, "deal not found")
        if d.status == "Won":
            invoice = db.query(Record).filter_by(
                object_type="invoice", name=f"Invoice for {d.name}",
                company_id=p.company_id).first()
            return {"deal": serialize(d),
                    "invoice": serialize(invoice) if invoice else None, "already_won": True}
        d.status = "Won"
        invoice = Record(object_type="invoice", name=f"Invoice for {d.name}",
                         status="Sent", detail=d.detail, amount=d.amount,
                         company_id=p.company_id)
        db.add(invoice)
        audit(db, f"Deal won, invoice created: {d.name}", p)
        db.commit()
        return {"deal": serialize(d), "invoice": serialize(invoice)}


def _payroll(p):
    with Session() as db:
        employees = db.query(Record).filter_by(
            object_type="employee", company_id=p.company_id).all()
        gross = sum(e.amount / 24 for e in employees)
        deductions = gross * 0.22
        return {"employees": len(employees), "gross": round(gross, 2),
                "estimated_deductions": round(deductions, 2),
                "net": round(gross - deductions, 2),
                "note": "Estimate only. Country tax filing is a later regulated step."}


@app.get("/api/payroll/run")
def payroll_run(authorization: str | None = Header(default=None),
                x_api_key: str | None = Header(default=None)):
    return _payroll(principal(authorization, x_api_key, "payroll"))


@app.post("/api/payroll/approve")
def payroll_approve(authorization: str | None = Header(default=None),
                    x_api_key: str | None = Header(default=None)):
    p = principal(authorization, x_api_key, "payroll", write=True)
    result = _payroll(p)
    with Session() as db:
        audit(db, f"Payroll approved: {result['employees']} employees, net {result['net']}", p)
        db.commit()
    return {**result, "status": "Approved"}
