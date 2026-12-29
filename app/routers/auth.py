from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
from app.schemas import UserResponse, UserRegister, UserLogin, TokenResponse
from app.database.database import get_db
from app import models
from app.security import hash_password, verify_password, create_access_token


router = APIRouter(
    prefix= "/auth",
    tags= ["Authentication"]
)


@router.post(
    "/register",
    response_model = UserResponse,
    status_code = status.HTTP_201_CREATED
)

def user_register(
    data : UserRegister,
    db : Session = Depends(get_db)):

    existing_user = db.scalar(
        select(models.User).where(
            or_(
                models.User.email ==  data.email,
                models.User.username == data.username
            )
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail= "Username or email already exists"
        )

    hashed_password = hash_password(data.password)

    new_user = models.User(
        username = data.username,
        email = data.email,
        hashed_password = hashed_password
    )

    try:
        db.add(new_user)
        db.commit()

    except IntegrityError as e:
        db.rollback()

        if getattr(e.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail= "Username or email already exists"
            ) from e

        raise


    db.refresh(new_user)
    return new_user

    
@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model= TokenResponse
)

def login_user(
    data: UserLogin, 
    db: Session = Depends(get_db)
):

    user = db.scalar(
        select(models.User).where(
            models.User.email == data.email
        )
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    verified_password = verify_password(data.password, user.hashed_password)

    if not (verified_password and user.is_active):
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(user.user_id)

    return{
        "access_token" : token,
        "token_type" : "bearer"
    }
 