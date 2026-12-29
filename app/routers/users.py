from fastapi import APIRouter, Depends, status
from app.dependencies import get_current_user
from app.schemas import UserResponse
from app import models

router = APIRouter(
    prefix= "/users",
    tags= ["Users"]
)

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK
)
def get_profile(
    current_user: models.User = Depends(get_current_user)
):
    return current_user