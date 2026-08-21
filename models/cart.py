from sqlalchemy import Integer,Column,ForeignKey,DateTime,Enum
from database.database import Base
from sqlalchemy.orm import relationship
from datetime import datetime,timezone
from enum import Enum as PyNum
import uuid
from sqlalchemy.dialects.postgresql import UUID

class CartStatus(PyNum):
    active = 'active'
    checked_out = 'checked_out'


class Cart(Base):
    __tablename__ = "cart"

    uuid = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,unique=True,nullable=False)
    user_id = Column(UUID(as_uuid=True),ForeignKey("user.uuid"),nullable=False)
    created_at = Column(DateTime,default=lambda:datetime.now(timezone.utc))
    updated_at = Column(DateTime,default=lambda:datetime.now(timezone.utc),onupdate=lambda:datetime.now(timezone.utc))
    # status = Column(Enum(CartStatus,values_callable=lambda enum_cls: [e.value for e in enum_cls]),default=CartStatus.ACTIVE,nullable=False)
    status = Column(Enum(CartStatus),default=CartStatus.active,nullable=False)
    user = relationship("User",back_populates="carts")

    items = relationship("CartItem",back_populates="cart")
