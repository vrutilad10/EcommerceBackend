from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from database.session import get_db
from models.category import Category
from models.user import User
from schemas.category import CategoryCreate,CategoryResponse,CategoryUpdate
from core.dependencies import get_current_user
from uuid import UUID


router = APIRouter(tags=["CATEGORIES"])

@router.post("/categories")
def create_category(category:CategoryCreate,
                    db:Session=Depends(get_db),
                    current_user:User=Depends(get_current_user)
                    ):

    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")
    
    new_category=Category(
        name=category.name,
        description=category.description
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)


    return new_category


@router.get("/categories",response_model=list[CategoryResponse])
def get_categories(db:Session=Depends(get_db),
                #    current_user:User=Depends(get_current_user)
                ):

    # if current_user.role != 'admin':
    #     raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
    #                         detail=f"Only admin can access")

    categories = db.query(Category).all()

    return categories


@router.get("/categories/{uuid}",response_model=CategoryResponse)
def get_category_by_id(uuid:UUID,
                       db:Session=Depends(get_db),
                       current_user:User=Depends(get_current_user)):

    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")
    
    category = db.query(Category).filter(Category.uuid == uuid,Category.is_deleted == False ).first()

    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Category not found")

    return category


@router.patch("/categories/{uuid}",response_model=CategoryResponse)
def update_category(uuid:UUID,
                    request:CategoryUpdate,
                    db:Session=Depends(get_db),
                    current_user:User=Depends(get_current_user)):

    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")

    category = db.query(Category).filter(Category.uuid == uuid).first()

    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Category not found")

    update_data = request.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        setattr(category,key,value)

    db.commit()
    db.refresh(category)

    return category


@router.delete("/categories/{uuid}")
def delete_category(uuid:UUID,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):

    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")
    
    category = db.query(Category).filter(Category.uuid == uuid).first()

    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Category not found")

    category.is_deleted = True

    db.commit()

    return {"message":"Category deleted successfully"}