from sqlalchemy import Column,Integer,String,ForeignKey
from sqlalchemy.orm import relationship
from database.database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid

class CartItem(Base):
    __tablename__ = "cart_item"

    uuid = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,unique=True,nullable=False)
    cart_id = Column(UUID(as_uuid=True),ForeignKey("cart.uuid"),nullable=False)
    product_id = Column(UUID(as_uuid=True),ForeignKey("product.uuid"),nullable=False)
    quantity = Column(Integer)

    cart= relationship("Cart",back_populates="items")