from datetime import datetime
from pydantic import BaseModel
from typing import Optional
from uuid import UUID

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str]= None 




class CategoryResponse(BaseModel):
    uuid: UUID
    name: str
    description: Optional[str]= None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes=True

class CategoryUpdate(BaseModel):
    name:Optional[str] = None
    description : Optional[str] = None
    