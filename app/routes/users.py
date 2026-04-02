from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserResponse, UserRoleUpdate
from app.services.user import get_all_users, update_user_role, delete_user
from app.dependencies import get_current_user, require_role
from app.models.user import User


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/", response_model=list[UserResponse])
def list_users(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    return get_all_users(db)


@router.put("/{user_id}/role", response_model=UserResponse)
def change_user_role(
    user_id: int,
    data: UserRoleUpdate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    return update_user_role(db, user_id, data.role.value)


@router.delete("/{user_id}")
def remove_user(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    return delete_user(db, user_id)
