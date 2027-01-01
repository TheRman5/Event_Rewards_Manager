from functools import lru_cache
from urllib.parse import urlparse
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from jwt import PyJWKClient
from sqlalchemy import text
from sqlalchemy.orm import Session
from .config import get_settings
from .database import get_db

bearer = HTTPBearer()


@lru_cache
def jwks_client():
    base = get_settings().supabase_url.rstrip("/")
    parsed = urlparse(base)
    if not base or parsed.scheme != "https" or not parsed.hostname:
        raise RuntimeError("SUPABASE_URL must be a valid HTTPS URL")
    return PyJWKClient(f"{base}/auth/v1/.well-known/jwks.json")


def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    cfg = get_settings()
    if not cfg.supabase_url:
        raise HTTPException(status_code=503, detail="Authentication not configured")
    try:
        token = credentials.credentials
        key = jwks_client().get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token, key.key, algorithms=["RS256", "ES256"],
            audience=cfg.supabase_jwt_audience,
            issuer=f"{cfg.supabase_url.rstrip('/')}/auth/v1",
            options={"require": ["exp", "iat", "sub", "iss", "aud"]},
        )
        user_id = payload["sub"]
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid access token") from exc
    profile = db.execute(text("""
        SELECT id, organization_id, role, is_active
        FROM public.profiles WHERE id = :id
    """), {"id": user_id}).mappings().first()
    if not profile or not profile["is_active"]:
        raise HTTPException(status_code=403, detail="Account not provisioned or inactive")
    return dict(profile)


def admin_user(user=Depends(current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user
