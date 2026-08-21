from pydantic import BaseModel,Field
from uuid import UUID


class CartItemCreate(BaseModel):
    product_id:UUID
    quantity:int=Field(...,gt=0)


class CartItemUpdate(BaseModel):
    quantity:UUID=Field(...,gt=0)

class CartItemResponse(BaseModel):

    product_id:UUID
    quantity:int

    class Config:
        from_attributes= True