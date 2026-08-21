from fastapi import Depends,status,HTTPException
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from sqlalchemy.orm import Session
from jose import JWTError,jwt
from core.config import settings
from database.session import get_db
from models.user import User

security=HTTPBearer()

def get_current_user(auth:HTTPAuthorizationCredentials=Depends(security),
                     db:Session=Depends(get_db)):

    token=auth.credentials
    try:
        payload=jwt.decode(token,settings.SECRET_KEY,algorithms=[settings.ALGORITHM])
        user_id = payload.get("uuid")
        print(user_id)
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Invalid Token")

    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid Token")

    user = db.query(User).filter(User.uuid == user_id).first()

    if not user:
        print("qq")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"User not found")

    return user

def admin(current_user:User=Depends(get_current_user)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"Only Admins can access")

    return current_user

def customer(current_user:User=Depends(get_current_user)):
    if current_user.role != 'customer':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"Only Customer can access")

    return current_user
    