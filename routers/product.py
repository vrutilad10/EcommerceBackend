from fastapi import APIRouter,Depends,HTTPException,status,UploadFile,File,Form,Query
from sqlalchemy import or_
from database.session import get_db
from sqlalchemy.orm import Session
from models.product import Product
from models.category import Category
from models.user import User
from core.dependencies import get_current_user
from schemas.product import ProductCreate,ProductResponse,ProductUpdate
from pathlib import Path
import shutil
from uuid import UUID
import uuid

router = APIRouter(tags=["PRODUCTS"])

UPLOAD_DIR=Path("uploads")
UPLOAD_DIR.mkdir(parents=True,exist_ok=True)

IMAGE_EXTENSIONS ={".jpg",".jpeg",".png"}

def validate_file(file:UploadFile,allowed_extensions:set,max_size:int):
    extension=Path(file.filename).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Invalid file type Only Allowed :{','.join(allowed_extensions)}")

    file.file.seek(0,2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > max_size:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"MAx file size must be less than 5MB")
    
@router.post("/products")
def create_products(name:str=Form(...),
                    description:str=Form(...),
                    price:float=Form(...),
                    stock:int=Form(...),
                    category_id:UUID=Form(...),
                    image:UploadFile=File(...),
                    db:Session=Depends(get_db),
                    current_user:User=Depends(get_current_user)
                    ):

    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")

    filename=f"{uuid.uuid4()}_{image.filename}"
    file_path= UPLOAD_DIR/filename

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(image.file,buffer)

    validate_file(image,allowed_extensions=IMAGE_EXTENSIONS,max_size=5*1024*1024)

    product=Product(
        name=name,
        description=description,
        price=price,
        stock=stock,
        image_url=str(file_path),
        category_id=category_id
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product

@router.get("/products",response_model=list[ProductResponse],)
def get_products(db:Session=Depends(get_db),
                #  current_user:User=Depends(get_current_user)
                 ):
    
    # if current_user.role != 'admin':
    #     raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
    #                         detail=f"Only admin can access")   
    
    product=db.query(Product).all()

    return product

@router.get("/products/{uuid}",response_model=ProductResponse)
def get_product_id(uuid:UUID,
                   db:Session=Depends(get_db),
                # current_user:User=Depends(get_current_user)
                   ):

    # if current_user.role != 'admin':
    #     raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
    #                         detail=f"Only admin can access")

    product = db.query(Product).filter(Product.uuid == uuid,Product.is_deleted == False).first()

    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Product not found")

    return product

@router.patch("/products/{uuid}")
def update_product(uuid:UUID,
                   request:ProductUpdate,
                   db:Session=Depends(get_db),
                   current_user:User=Depends(get_current_user)
                   ):

    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")

    product = db.query(Product).filter(Product.uuid == uuid).first()

    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Product not found")

    update_data = request.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        setattr(product,key,value)

    # product.name = update_data.name
    # product.description = update_data.description
    # product.price = update_data.price
    # product.stock = update_data.stock
    # product.image_url = update_data.image_url
    # product.category_id = update_data.category_id

    db.commit()
    db.refresh(product)

    return product

@router.get("/search")
def search_products(keyword :str=Query(None),
                 category:str = Query(None),
                 min_price:int=Query(None),
                 max_price:int=Query(None),
                 sort_by:str=Query(None),  
                 sort_order:str=Query("asc"),
                 skip:int=Query(0,ge=0),             
                 limit:int=Query(10,ge=0,le=100),
                 db:Session=Depends(get_db)):

    query = db.query(Product)

    if keyword:
        query = query.filter(
            or_(Product.name.ilike(f"%{keyword}%"),
                    (Product.description.ilike(f"%{keyword}%"))))


    if category:
        query = query.join(Product.category).filter(Category.name.ilike(category))

    if min_price is not None:
        query = query.filter(Product.price >= min_price)

    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    if sort_by and hasattr(Product,sort_by):
        column = getattr(Product,sort_by)

        if sort_order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())


    prod = query.offset(skip).limit(limit).all()    

    return prod
        
   
@router.delete("/products/{uuid}")
def delete_product(uuid:UUID,
                   db:Session=Depends(get_db),
                   current_user:User=Depends(get_current_user)):

    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=f"Only admin can access")
    product = db.query(Product).filter(Product.uuid == uuid ).first()

    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Product not found")

    product.is_deleted = True

    db.commit()

    return {"message":"Product deleted successfully "}