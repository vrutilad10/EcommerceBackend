from sqlalchemy import Column,Integer,String,Boolean,Float,DateTime
from database.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime, timezone

class Category(Base):
    __tablename__ = "category"

    uuid = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,unique=True,nullable=False)
    name = Column(String)
    description = Column(String)

    is_active = Column(Boolean,default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    is_deleted=Column(Boolean,default=False)
    
    products = relationship("Product",back_populates="category")