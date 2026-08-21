from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    DB_NAME:str
    DB_USER:str
    DB_PASSWORD:str
    DB_HOST:str
    DB_PORT:int

    SECRET_KEY:str
    ALGORITHM:str
    ACCESS_TOKEN_EXPIRE_MINUTES:int

    # EMAIL_HOST:str
    # EMAIL_PORT:int
    # EMAIL_ADDRESS:str
    # EMAIL_PASSWORD:str

    REDIS_HOST:str
    REDIS_PORT:str
    REDIS_DB:str

    model_config=SettingsConfigDict(
        env_file=".env")
    
settings= Settings()