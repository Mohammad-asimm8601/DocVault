from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.security import verify_access_token
from app import models

bearer_scheme = HTTPBearer()

def get_current_user(
        credentials : HTTPAuthorizationCredentials = Depends(bearer_scheme),
        db : Session = Depends(get_db)
) -> models.User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    token = credentials.credentials

    user_id = verify_access_token(token)

    if user_id is None:
        raise credentials_exception
    
    user = db.get(models.User, user_id)

    if user is None:
         raise credentials_exception
    
    if not user.is_active:
        raise HTTPException(
            status_code= status.HTTP_403_FORBIDDEN,
            detail= "Account is inactive"
           
        )
    
    return user

def require_admin(
        current_user : models.User = Depends(get_current_user)) -> models.User:

    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail= "Admin access required"
        )

    return current_user