from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from database.session import get_db
from models.cart import Cart,CartStatus
from models.cartitem import CartItem
from models.user import User
from models.product import Product
from schemas.cart import CartResponse
from schemas.cartitem import CartItemResponse,CartItemCreate,CartItemUpdate
from core.dependencies import get_current_user
from core.cache import invalidate_cart_cache,get_cart_cache,set_cart_cache
from uuid import UUID


router = APIRouter(tags=["Cart"])

@router.post("/cart/items")
def add_to_cart(request:CartItemCreate,
                db:Session=Depends(get_db),
                current_user:User=Depends(get_current_user)
                ):

    cart= db.query(Cart).filter(Cart.user_id == current_user.uuid,
                                Cart.status == CartStatus.active).first()

    if not cart:
        cart = Cart(
            user_id = current_user.uuid,
            status=CartStatus.active
        )

        db.add(cart)
        db.commit()
        db.refresh(cart)

        # return cart

    product = db.query(Product).filter(Product.uuid == request.product_id).first()

    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Product not found")


    if product.stock < request.quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Not enough stock")

    cart_item= db.query(CartItem).filter(CartItem.cart_id == cart.uuid,
                                         CartItem.product_id == request.product_id).first()

    if cart_item:
        cart_item.quantity += request.quantity
    else:
        cart_item=CartItem(
            cart_id=cart.uuid,
            product_id = request.product_id,
            quantity=request.quantity

        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)

    invalidate_cart_cache(current_user.uuid)
    return cart_item

@router.get("/cart")
def get_cart(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    cached = get_cart_cache(current_user.uuid)
    if cached:
        return {"message":"Cart fetched successfully","cart":cached,"source":"cache"}

    cart = db.query(Cart).filter(Cart.user_id == current_user.uuid,
                                 Cart.status == CartStatus.active).first()

    if not cart:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Cart not found")


    if not cart.items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Cart is empty")

    cart_response = CartResponse.model_validate(cart)
    cart_data = cart_response.model_dump(mode="json")

    set_cart_cache(current_user.uuid,cart_data)

    return {"message":"Cart fetched successfully",
            "cart":cart_data,
            "source":"db"
            }

@router.patch("/cart/items/{uuid}")
def update_cart_item(uuid:UUID,
                request:CartItemUpdate,
                db:Session=Depends(get_db),
                current_user:User=Depends(get_current_user)):

    cart_item = db.query(CartItem).join(Cart).filter(CartItem.uuid == uuid,
                                                     Cart.user_id == current_user.uuid,
                                                     Cart.status == CartStatus.active).first()

    if not cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Cart not found")

    cart_item.quantity = request.quantity

    db.commit()
    db.refresh(cart_item)

    invalidate_cart_cache(current_user.uuid)
    return cart_item

@router.delete("/cart/items/{uuid}")
def delete_cart_items(uuid:UUID,
                      db:Session=Depends(get_db),
                      current_user:User=Depends(get_current_user)):

    cart_item = db.query(CartItem).join(Cart).filter(CartItem.uuid == uuid,
                                                     Cart.user_id == current_user.uuid,
                                                     Cart.status == CartStatus.active).first()

    if not cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Cart Item not found")

    db.delete(cart_item)
    db.commit()

    invalidate_cart_cache(current_user.uuid)
    return {"message":"Cart Item removed successfully"}





    

    





    