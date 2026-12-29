from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app import models
from app.schemas import UserResponse
from app.database.database import get_db
from app.dependencies import require_admin

router = APIRouter(
    prefix= "/admin",
    tags= ["Admin"]
)

@router.get(
    "/users",
    response_model= list[UserResponse],
    status_code=status.HTTP_200_OK
)

def admin(
    db: Session = Depends(get_db),
    current_user : models.User = Depends(require_admin)
):
    users = db.scalars(select(models.User)).all()

    return users


@router.patch(
    "/users/{user_id}/deactivate",
    status_code=status.HTTP_200_OK
)
def deactivate_user(
    user_id : int,
    db: Session = Depends(get_db),
    current_user : models.User = Depends(require_admin)
):
    user = db.get(models.User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail = "User not found"
    )

    if user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail = "You can't deactivate this account"
    )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail = "User already inactive"
    )

    user.is_active = False

    db.commit()

    return {
        "message": f"User {user_id} is deactivated successfully"
    }