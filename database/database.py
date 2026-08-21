from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from core.config import settings

connection_url = f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"

engine = create_engine(connection_url,echo=True)

Base=declarative_base()

