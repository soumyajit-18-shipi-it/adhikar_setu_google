from __future__ import annotations

import os
import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ...api.dependencies import get_current_user
from ...core.security import create_access_token
from ...db.session import get_db
from ...models.entities import User


logger = logging.getLogger(__name__)


router = APIRouter(prefix="/auth", tags=["auth"])


class GoogleAuthRequest(BaseModel):
    id_token: str = Field(..., min_length=1)


class AuthenticatedUser(BaseModel):
    id: str
    googleId: str
    name: str
    email: str
    profileImage: str | None = None
    role: str
    createdAt: str
    updatedAt: str
    lastLogin: str | None = None


class GoogleAuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: AuthenticatedUser


class UserResponse(BaseModel):
    user: AuthenticatedUser


def _serialize_user(user: User) -> AuthenticatedUser:
    return AuthenticatedUser(
        id=user.id,
        googleId=user.google_id,
        name=user.name,
        email=user.email,
        profileImage=user.profile_image,
        role=user.role,
        createdAt=user.created_at.isoformat() if user.created_at else datetime.now(timezone.utc).isoformat(),
        updatedAt=user.updated_at.isoformat() if user.updated_at else datetime.now(timezone.utc).isoformat(),
        lastLogin=user.last_login.isoformat() if user.last_login else None,
    )


@router.post("/google", response_model=GoogleAuthResponse)
async def authenticate_google_user(payload: GoogleAuthRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    client_id = os.getenv("GOOGLE_CLIENT_ID") or os.getenv("NEXT_PUBLIC_GOOGLE_CLIENT_ID")
    if not client_id:
        raise HTTPException(status_code=500, detail="GOOGLE_CLIENT_ID is not configured")

    logger.info("google auth request received")

    try:
        verified_claims = google_id_token.verify_oauth2_token(
            payload.id_token,
            google_requests.Request(),
            client_id,
        )
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Unable to verify Google identity token") from exc

    google_id = str(verified_claims.get("sub") or "").strip()
    email = str(verified_claims.get("email") or "").strip().lower()
    name = str(verified_claims.get("name") or verified_claims.get("email") or "Google User").strip()
    picture = verified_claims.get("picture")

    if not google_id or not email:
        raise HTTPException(status_code=401, detail="Google account details are incomplete")

    user = db.query(User).filter(User.google_id == google_id).one_or_none()
    now = datetime.now(timezone.utc)

    if user is None:
        user = User(
            google_id=google_id,
            name=name,
            email=email,
            profile_image=picture,
            role="MSME_USER",
            last_login=now,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info("created backend user for google_id=%s", google_id)
    else:
        user.name = name
        user.email = email
        user.profile_image = picture
        user.last_login = now
        db.commit()
        db.refresh(user)
        logger.info("updated backend user for google_id=%s", google_id)

    token = create_access_token(
        subject=user.id,
        extra_claims={"google_id": user.google_id, "email": user.email, "role": user.role},
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 60 * 24 * 7,
        "user": _serialize_user(user),
    }


@router.get("/me", response_model=UserResponse)
async def read_current_user(current_user: User = Depends(get_current_user)) -> dict[str, Any]:
    logger.info("current user lookup for user_id=%s", current_user.id)
    return {"user": _serialize_user(current_user)}
