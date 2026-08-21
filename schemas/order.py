from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from schemas.orderitem import OrderItemResponse


class OrderCreate(BaseModel):
    shipping_address:str


class OrderResponse(BaseModel):
    user_id:UUID
    total_amount:float
    status:str
    shipping_address:str
    created_at:datetime
    order_items :list[OrderItemResponse]

    class Config:
        from_attributes = True