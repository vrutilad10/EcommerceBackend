from datetime import datetime
from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class ProductCreate(BaseModel):
    name: str
    description: Optional[str]= None
    price: float
    stock: int
    image_url: str | None = None
    category_id: UUID


class ProductResponse(BaseModel):
    uuid: UUID
    name: str
    description: Optional[str]= None
    price: float
    stock: int
    image_url: Optional[str]= None
    is_active: bool
    category_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes=True

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description : Optional[str] = None
    price:Optional[float] = None
    stock:Optional[int] = None
    category_id :Optional[UUID] = None

