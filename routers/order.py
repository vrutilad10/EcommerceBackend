from fastapi import APIRouter,Depends,HTTPException,status
from models.order import Order,OrderStatus
from models.orderitem import OrderItem
from models.cart import Cart,CartStatus
from models.cartitem import CartItem
from models.product import Product
from schemas.order import OrderResponse
from models.user import User
from schemas.orderitem import OrderItemResponse
from schemas.order import OrderResponse,OrderCreate
from sqlalchemy.orm import Session
from database.session import get_db
from core.dependencies import get_current_user
from uuid import UUID

router = APIRouter(tags= ['Order'])

ALLOWED_TRANSITIONS = {
     OrderStatus.pending:[OrderStatus.confirmed,OrderStatus.cancelled],
     OrderStatus.confirmed:[OrderStatus.processing,OrderStatus.cancelled],
     OrderStatus.processing:[OrderStatus.shipping],
     OrderStatus.shipping:[OrderStatus.delivered],
     OrderStatus.delivered:[],
     OrderStatus.cancelled:[]
}

def update_order_status(order:Order,new_status:OrderStatus):
    allowed_status = ALLOWED_TRANSITIONS.get(order.status,[])

    if new_status not in allowed_status:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Cannot change order status"
                            f"from: {order.status.value}"
                            f"to: {new_status.value}")

    order.status = new_status


@router.post("/orders")
def create_order(order:OrderCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):

    cart = db.query(Cart).filter(Cart.user_id == current_user.uuid,
                                Cart.status == CartStatus.active).first()

    if not cart:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Active cart not found")

    cart_item = db.query(CartItem).filter(CartItem.cart_id == cart.uuid).all()

    if not cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail=f"Cart is empty")


    total_amount = 0

    for item in cart_item:

        product = db.query(Product).filter(Product.uuid == item.product_id).first()

        if not product :
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Product not found")

        if not product.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail=f"{product.name} is not active")

        if product.stock < item.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail=f"Not enough stock") 

        total_amount += product.price * item.quantity

    new_order = Order(
        user_id = current_user.uuid,
        total_amount = total_amount,
        shipping_address = order.shipping_address

    )

    db.add(new_order)
    db.flush()

    for item in cart_item:
        product = db.query(Product).filter(Product.uuid == item.product_id).first()

        order_item = OrderItem(
            order_id = new_order.uuid,
            product_id= product.uuid,
            quantity= item.quantity,
            price = product.price
        )

        db.add(order_item)

        product.stock -= item.quantity

    for item in cart_item:
        db.delete(cart_item)

    db.commit()
    db.refresh(new_order)

    return {"message":"Order created successfully",
            "order":new_order}


@router.get("/orders",response_model=list[OrderResponse])
def get_orders(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"Only Admin can view all orders")

    orders = db.query(Order).all()

    return orders

@router.get("/orders/{uuid}")
def get_own_order(uuid:UUID,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):

    order = db.query(Order).filter(Order.uuid == uuid,
                                   Order.user_id == current_user.uuid,
                                   Order.status == OrderStatus.pending).first()

    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Order not found")

    return order


@router.patch("/orders/{uuid}/confirm")
def confirm_order(uuid:UUID,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    order = db.query(Order).filter(Order.uuid == uuid,
                                   Order.user_id == current_user.uuid,
                                   Order.status == OrderStatus.pending).first()

    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Pending Order not found")

    order.status = OrderStatus.confirmed
    db.commit()
    db.refresh(order)

    return order

@router.patch("/ordres/{uuid}/cancel")
def cancel_order(
    uuid: UUID,
    db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    order = db.query(Order).filter(
                                    Order.uuid == uuid,
                                    Order.user_id == current_user.uuid).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    update_order_status(order, OrderStatus.cancelled)

    db.commit()
    db.refresh(order)

    return order


    


        
    