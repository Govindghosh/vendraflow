from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.logging import request_id_ctx
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshRequest
from app.services.auth_service import authenticate_user, build_user_profile, refresh_user_tokens

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    result = authenticate_user(db, payload.email, payload.password)
    return {
        "data": result.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/refresh")
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    result = refresh_user_tokens(db, payload.refresh_token)
    return {
        "data": result.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.get("/me")
def me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    profile = build_user_profile(db, current_user)
    return {
        "data": profile.model_dump(mode="json"),
        "meta": {"request_id": request_id_ctx.get()},
    }


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)) -> dict[str, object]:
    return {
        "data": {"logged_out": True, "user_id": str(current_user.id)},
        "meta": {"request_id": request_id_ctx.get()},
    }
