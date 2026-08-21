from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from database.session import get_db
from schemas.user import UserCreate,UserResponse
from schemas.auth import UserLogin,Token
from models.user import User
from core.jwttoken import create_access_token
from core.security import Hash


router = APIRouter(tags=["AUTHENTICATION"])

@router.post('/register',response_model=UserResponse)
def register(request:UserCreate,db:Session=Depends(get_db)):


    existing_user=db.query(User).filter(User.email == request.email).first()

    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="email already exists")
    user= User(
        name=request.name,
        email=request.email,
        password=Hash.bcrypt(request.password),
        role=request.role
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

@router.post("/login")
def login(request:UserLogin,db:Session=Depends(get_db)):

    user = db.query(User).filter(User.email == request.email).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="User not found")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="User is inactive")
           
    if not Hash.verify(request.password,user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid password")

    access_token=create_access_token(data={"uuid":str(user.uuid)})

    return {"access_token":access_token,"token_type":"bearer"}