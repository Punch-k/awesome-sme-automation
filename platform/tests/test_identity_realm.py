"""Realm-as-code contract: identity/sme-realm.json must match what the API
expects (auth.py roles + company_id claim) and what the browser sign-in
needs (public client, standard flow, PKCE S256, no implicit/direct grants).
Import itself runs inside Keycloak at startup (--import-realm); this test
guards the file so a rename in auth.py cannot silently break provisioning.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "platform" / "backend"))
import auth as authmod  # noqa: E402

REALM = json.loads((ROOT / "platform" / "identity" / "sme-realm.json").read_text())


def test_realm_roles_match_api_permissions():
    realm_roles = {r["name"] for r in REALM["roles"]["realm"]}
    api_roles = set(authmod.PERMISSIONS) | {"owner", "admin"}
    assert realm_roles == api_roles
    assert REALM["realm"] == "sme" and REALM["enabled"] is True
    # New users start read-only, never with people/payroll access.
    assert REALM["defaultRole"]["composites"]["realm"] == ["viewer"]
    assert REALM["registrationAllowed"] is False


def test_web_client_is_public_pkce_only():
    (client,) = [c for c in REALM["clients"] if c["clientId"] == "sme-web"]
    assert client["publicClient"] is True
    assert client["standardFlowEnabled"] is True
    assert client["implicitFlowEnabled"] is False
    assert client["directAccessGrantsEnabled"] is False
    assert client["attributes"]["pkce.code.challenge.method"] == "S256"
    assert "secret" not in client


def test_company_id_claim_mapper_feeds_tenancy():
    (client,) = REALM["clients"]
    (mapper,) = client["protocolMappers"]
    assert mapper["protocolMapper"] == "oidc-usermodel-attribute-mapper"
    cfg = mapper["config"]
    assert cfg["user.attribute"] == "company_id"
    assert cfg["claim.name"] == "company_id"
    assert cfg["access.token.claim"] == "true"
    assert cfg["jsonType.label"] == "long"


def test_compose_imports_realm_on_startup():
    compose = (ROOT / "platform" / "docker-compose.yml").read_text()
    assert "--import-realm" in compose
    assert "./identity:/opt/keycloak/data/import:ro" in compose
