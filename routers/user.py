
from fastapi import APIRouter,Depends,HTTPException,status
from database.session import get_db
from schemas.user import UserResponse
from sqlalchemy.orm import Session
from models.user import User
from core.dependencies import get_current_user,admin

router = APIRouter(tags=["Users"])

@router.get('/users',response_model=list[UserResponse])
def get_users(db:Session=Depends(get_db),
              current_user:User=Depends(get_current_user)
              ):
  
    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")

    users = db.query(User).all()

    return users







