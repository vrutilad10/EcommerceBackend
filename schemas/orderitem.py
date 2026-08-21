from pydantic import BaseModel
from uuid import UUID

class OrderItemResponse(BaseModel):
    order_id:UUID
    product_id:UUID
    quantity:int
    price:float

    class Config:
        from_attributes = True