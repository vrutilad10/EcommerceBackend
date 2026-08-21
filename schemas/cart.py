from pydantic import BaseModel
from datetime import datetime
from schemas.cartitem import CartItemResponse
from uuid import UUID

class CartResponse(BaseModel):

    user_id:UUID
    status:str
    created_at:datetime
    updated_at:datetime
    items:list[CartItemResponse]=[]

    class Config:
        from_attributes=True
        