from pydantic import BaseModel, Field, EmailStr, ConfigDict
from datetime import datetime

class UserRegister(BaseModel):
    username : str = Field(min_length=3, max_length= 50)
    email : EmailStr
    password : str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email : EmailStr
    password : str


class UserResponse(BaseModel):
    user_id : int
    username : str
    email : EmailStr
    is_active : bool
    role : str
    created_at : datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token : str
    token_type : str