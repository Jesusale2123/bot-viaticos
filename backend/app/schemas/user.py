from pydantic import BaseModel, EmailStr
from typing import Optional

class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: str

class UserCreate(UserBase):
    password: str
    admin_key: Optional[str] = None  # Nueva variable opcional

class UserResponse(UserBase):
    disabled: bool = False
    admin: bool = False

class Token(BaseModel):
    access_token: str
    token_type: str

## Se utliza para la busqueda y operaciones de usuarios en la base de datos ##
class UserInDB(UserBase):
    id: int
    hashed_password: str
    disabled: bool = False
