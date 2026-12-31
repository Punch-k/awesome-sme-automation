import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import jwt  # noqa: E402
import pytest  # noqa: E402

import auth  # noqa: E402

SECRET = "test-secret-not-for-production-0123456789"


def token(roles, company_id=7, **extra):
    claims = {"sub": "user-1", "preferred_username": "hr.one",
              "realm_access": {"roles": roles},
              "exp": int(time.time()) + 600, **extra}
    if company_id is not None:
        claims["company_id"] = company_id
    return jwt.encode(claims, SECRET, algorithm="HS256")


@pytest.fixture(autouse=True)
def dev_jwt(monkeypatch):
    monkeypatch.setenv("SME_JWT_SECRET", SECRET)
    monkeypatch.delenv("SME_OIDC_ISSUER", raising=False)
    monkeypatch.delenv("SME_API_KEY", raising=False)


def test_hr_token_roles_and_tenant():
    p = auth.get_principal(f"Bearer {token(['hr'])}")
    assert (p.actor, p.company_id, p.mode) == ("hr.one", 7, "dev-jwt")
    assert auth.can(p, "candidate", write=True)
    assert not auth.can(p, "payroll", write=True)
    assert not auth.can(p, "invoice")


def test_finance_payroll_and_audit_but_not_candidates():
    p = auth.get_principal(f"Bearer {token(['finance'])}")
    assert auth.can(p, "payroll", write=True) and auth.can(p, "audit")
    assert not auth.can(p, "candidate")


def test_missing_company_claim_rejected():
    with pytest.raises(auth.AuthError) as e:
        auth.get_principal(f"Bearer {token(['admin'], company_id=None)}")
    assert e.value.status == 403


def test_no_token_and_bad_token_rejected():
    with pytest.raises(auth.AuthError):
        auth.get_principal(None)
    with pytest.raises(auth.AuthError):
        auth.get_principal("Bearer not-a-token")


def test_client_roles_merged():
    t = token([], resource_access={"sme-api": {"roles": ["sales"]}})
    p = auth.get_principal(f"Bearer {t}")
    assert auth.can(p, "deal", write=True) and not auth.can(p, "employee")


def test_api_key_and_demo_modes(monkeypatch):
    monkeypatch.delenv("SME_JWT_SECRET")
    monkeypatch.setenv("SME_API_KEY", "k")
    assert auth.get_principal(x_api_key="k").is_admin
    viewer = auth.get_principal()
    assert auth.can(viewer, "deal") and not auth.can(viewer, "deal", write=True)
    with pytest.raises(auth.AuthError):
        auth.get_principal(x_api_key="wrong")
    monkeypatch.delenv("SME_API_KEY")
    assert auth.get_principal().mode == "demo"


def test_public_config_oidc_has_no_secret(monkeypatch):
    monkeypatch.setenv("SME_OIDC_ISSUER", "https://sso.example.com/realms/sme/")
    monkeypatch.setenv("SME_OIDC_CLIENT_ID", "sme-web")
    cfg = auth.public_config()
    assert cfg["mode"] == "oidc" and cfg["client_id"] == "sme-web"
    assert cfg["authorization_endpoint"].endswith("/protocol/openid-connect/auth")
    assert cfg["token_endpoint"].endswith("/protocol/openid-connect/token")
    assert cfg["end_session_endpoint"].endswith("/protocol/openid-connect/logout")
    assert not any("secret" in k or "key" in k for k in cfg)


def test_public_config_without_oidc(monkeypatch):
    monkeypatch.delenv("SME_OIDC_ISSUER", raising=False)
    monkeypatch.delenv("SME_API_KEY", raising=False)
    assert auth.public_config()["mode"] == "demo"
    monkeypatch.setenv("SME_API_KEY", "k")
    cfg = auth.public_config()
    assert cfg["mode"] == "api-key" and cfg["authorization_endpoint"] is None
