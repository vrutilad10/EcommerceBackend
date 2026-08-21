from sqlalchemy import Integer,Column,String,Boolean,DateTime
from database.database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "user"

    uuid= Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,unique=True,nullable=False)

    name = Column(String)
    email=Column(String)
    password = Column(String) 
    role = Column(String)
    is_active = Column(Boolean,default=False)
    created_at = Column(DateTime,default=lambda:datetime.now(timezone.utc))
    updated_at = Column(DateTime,default=lambda:datetime.now(timezone.utc),onupdate=lambda:datetime.now(timezone.utc))

    is_deleted = Column(Boolean,default=False)

    carts = relationship("Cart",back_populates="user")

    orders = relationship("Order",back_populates="user")

