from sqlalchemy import Column,Integer,String,Boolean,Float,DateTime,ForeignKey
from database.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime, timezone


class Product(Base):
    __tablename__ = "product"

    uuid = Column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4,unique=True,nullable=False)
    name = Column(String)
    description = Column(String)
    price = Column(Float)
    stock = Column(Integer)
    
    image_url = Column(String,nullable=True)
    is_active = Column(Boolean,default=False)
    created_at = Column(DateTime,default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime,default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    is_deleted=Column(Boolean,default=False)
    
    category_id = Column(UUID(as_uuid=True),ForeignKey("category.uuid"),nullable=False) 
    
    category = relationship("Category",back_populates= "products")
    order_item = relationship("OrderItem",back_populates="product")    
