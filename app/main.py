from fastapi import FastAPI
from routers import auth,user,category,product,cart,order
import models

app = FastAPI()


app.include_router(
    auth.router,
    prefix = "/auth"
)
app.include_router(
    user.router,
    prefix='/api'
)
app.include_router(
    category.router,
    prefix="/api"
)
app.include_router(
    product.router,
    prefix="/api"
)
app.include_router(
    cart.router,
    prefix="/api"
)
app.include_router(
    order.router,
    prefix='/api'
)