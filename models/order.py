from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey,Enum
from database.database import Base
from datetime import datetime,timezone
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from enum import Enum as PyNum
import uuid


class OrderStatus(PyNum):
    pending ='pending'
    confirmed = 'confirmed'
    processing = 'processing'
    shipping = 'shipping'
    delivered = 'delivered'
    cancelled ='cancelled'

class Order(Base):
    __tablename__ = "order"

    uuid = Column(UUID(as_uuid = True),primary_key=True,default=uuid.uuid4,unique=True,nullable=False)
    user_id = Column(UUID(as_uuid = True),ForeignKey("user.uuid"),nullable=False)
    total_amount = Column(Float)
    status = Column(Enum(OrderStatus),default=OrderStatus.pending,nullable=False)
    shipping_address = Column(String)
    created_at = Column(DateTime,default=lambda: datetime.now(timezone.utc))

    user = relationship("User",back_populates="orders")

    order_item = relationship("OrderItem",back_populates="order")