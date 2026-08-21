from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class UserCreate(BaseModel):
    name:str
    email:str
    password:str
    role:str

class UserResponse(BaseModel):
    uuid:UUID
    name:str
    email:str
    role:str
    is_active:bool
    created_at:datetime


    class Config():
        from_attributes=True

