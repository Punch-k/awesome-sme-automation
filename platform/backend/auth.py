"""Identity, roles and tenancy for the SME Automation API.

Modes, in priority order:
1. Keycloak/OIDC: SME_OIDC_ISSUER set (e.g. https://sso.example.com/realms/sme).
   Bearer access tokens are verified RS256 against the realm JWKS
   ({issuer}/protocol/openid-connect/certs), issuer and expiry checked,
   audience checked when SME_OIDC_AUDIENCE is set. Roles come from
   realm_access.roles and resource_access.*.roles. The tenant comes from
   the SME_COMPANY_CLAIM claim (default "company_id"); a token without it
   is rejected, so tenancy can never silently default in production.
2. Dev JWT: SME_JWT_SECRET set. HS256 tokens, same claims. Local/test only.
3. API key: SME_API_KEY set. Matching X-API-Key is admin; no key is a
   read-limited viewer; a wrong key is rejected.
4. Demo: nothing set. Local admin, company 1. Never deploy like this.

No code is reused from Keycloak (Apache-2.0, run as a separate service);
PyJWT (MIT) verifies tokens.

Browser login uses Authorization Code + PKCE (S256) as a public client:
no client secret ever reaches the browser (RFC 7636; Keycloak standard
flow). public_config() exposes only the public endpoints the UI needs.
"""
import os
from dataclasses import dataclass, field


class AuthError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class Principal:
    actor: str
    roles: set = field(default_factory=set)
    company_id: int = 1
    mode: str = "demo"

    @property
    def is_admin(self):
        return bool(self.roles & {"owner", "admin"})


# role -> {object kind: "rw" or "r"}; payroll/audit are pseudo-kinds.
PERMISSIONS = {
    "hr": {"candidate": "rw", "employee": "rw", "work": "rw", "company": "r"},
    "finance": {"invoice": "rw", "work": "rw", "company": "r", "deal": "r",
                "payroll": "rw", "audit": "r"},
    "sales": {"company": "rw", "deal": "rw", "campaign": "rw", "invoice": "r"},
    "marketing": {"campaign": "rw", "company": "r"},
    "ops": {"inventory": "rw", "work": "rw", "company": "r"},
    "viewer": {"company": "r", "deal": "r", "campaign": "r",
               "inventory": "r", "work": "r"},
}


def can(principal, kind, write=False):
    if principal.is_admin:
        return True
    for role in principal.roles:
        grant = PERMISSIONS.get(role, {}).get(kind)
        if grant == "rw" or (grant == "r" and not write):
            return True
    return False


def require(principal, kind, write=False):
    if not can(principal, kind, write):
        raise AuthError(403, f"role(s) {sorted(principal.roles)} cannot "
                             f"{'write' if write else 'read'} {kind}")


def roles_from_claims(claims):
    roles = set((claims.get("realm_access") or {}).get("roles") or [])
    for client in (claims.get("resource_access") or {}).values():
        roles.update((client or {}).get("roles") or [])
    if isinstance(claims.get("roles"), list):
        roles.update(claims["roles"])
    return {str(r).lower() for r in roles}


def principal_from_claims(claims, mode):
    claim = os.environ.get("SME_COMPANY_CLAIM", "company_id")
    raw = claims.get(claim)
    try:
        company_id = int(raw)
    except (TypeError, ValueError):
        raise AuthError(403, f"token missing integer {claim} claim")
    actor = claims.get("preferred_username") or claims.get("sub") or "unknown"
    return Principal(actor=str(actor), roles=roles_from_claims(claims),
                     company_id=company_id, mode=mode)


_jwks_client = None


def _verify_bearer(token):
    import jwt  # PyJWT, MIT

    issuer = os.environ.get("SME_OIDC_ISSUER")
    audience = os.environ.get("SME_OIDC_AUDIENCE") or None
    try:
        if issuer:
            global _jwks_client
            if _jwks_client is None:
                jwks_url = os.environ.get(
                    "SME_OIDC_JWKS_URL",
                    issuer.rstrip("/") + "/protocol/openid-connect/certs")
                _jwks_client = jwt.PyJWKClient(jwks_url)
            key = _jwks_client.get_signing_key_from_jwt(token).key
            claims = jwt.decode(token, key, algorithms=["RS256"],
                                issuer=issuer, audience=audience,
                                options={"verify_aud": audience is not None})
            return principal_from_claims(claims, "oidc")
        secret = os.environ.get("SME_JWT_SECRET")
        claims = jwt.decode(token, secret, algorithms=["HS256"],
                            audience=audience,
                            options={"verify_aud": audience is not None})
        return principal_from_claims(claims, "dev-jwt")
    except AuthError:
        raise
    except Exception as exc:  # expired, bad signature, wrong issuer, ...
        raise AuthError(401, f"invalid token: {exc.__class__.__name__}")


def get_principal(authorization=None, x_api_key=None):
    if os.environ.get("SME_OIDC_ISSUER") or os.environ.get("SME_JWT_SECRET"):
        if not authorization or not authorization.lower().startswith("bearer "):
            raise AuthError(401, "bearer token required")
        return _verify_bearer(authorization.split(" ", 1)[1].strip())
    expected = os.environ.get("SME_API_KEY")
    if expected:
        if x_api_key is None:
            return Principal(actor="viewer", roles={"viewer"}, mode="api-key")
        if x_api_key != expected:
            raise AuthError(401, "invalid API key")
        return Principal(actor="owner", roles={"admin"}, mode="api-key")
    return Principal(actor="owner", roles={"admin"}, mode="demo")


def public_config():
    """Public OIDC settings for the browser login flow. Never secrets."""
    issuer = os.environ.get("SME_OIDC_ISSUER")
    if not issuer:
        mode = "api-key" if os.environ.get("SME_API_KEY") else "demo"
        return {"mode": mode, "issuer": None, "client_id": None,
                "authorization_endpoint": None, "token_endpoint": None,
                "end_session_endpoint": None, "scope": None}
    base = issuer.rstrip("/") + "/protocol/openid-connect"
    return {"mode": "oidc", "issuer": issuer,
            "client_id": os.environ.get("SME_OIDC_CLIENT_ID", "sme-web"),
            "authorization_endpoint": base + "/auth",
            "token_endpoint": base + "/token",
            "end_session_endpoint": base + "/logout",
            "scope": os.environ.get("SME_OIDC_SCOPE", "openid profile email")}
