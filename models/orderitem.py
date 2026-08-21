from sqlalchemy import Column,ForeignKey,Integer,String,Float
from database.database import Base
from sqlalchemy.orm import relationship
import uuid 
from sqlalchemy.dialects.postgresql import UUID




class OrderItem(Base):
    __tablename__ = "order_item"

    uuid = Column(UUID(as_uuid = True),primary_key=True,default=uuid.uuid4,unique=True,nullable=False)
    order_id = Column(UUID(as_uuid = True),ForeignKey("order.uuid"),nullable=False)
    product_id = Column(UUID(as_uuid = True),ForeignKey("product.uuid"),nullable=False)
    quantity = Column(Integer)
    price = Column(Float)

    order = relationship("Order",back_populates="order_item")
    product = relationship("Product",back_populates="order_item")
