
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import (
    init_db,
    get_products,
    create_order,
    pay_order
)

from backend.ai_agent import shopping_assistant


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="NovaShop AI API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=20)


class OrderRequest(BaseModel):
    items: list[OrderItem] = Field(min_length=1, max_length=20)


@app.get("/")
def home():
    return {"message": "NovaShop AI is running!"}


@app.get("/products")
def products():
    return get_products()


@app.post("/chat")
def chat(request: ChatRequest):
    return shopping_assistant(request.message)


@app.post("/orders")
def orders(request: OrderRequest):
    try:
        result = create_order([
            item.model_dump() for item in request.items
        ])
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/pay/{order_id}")
def payment(order_id: int):
    success = pay_order(order_id)

    if not success:
        raise HTTPException(
            status_code=400,
            detail="سفارش پیدا نشد یا قبلاً پرداخت شده است."
        )

    return {
        "message": "پرداخت آزمایشی موفق بود.",
        "order_id": order_id,
        "status": "paid",
        "demo": True
    }
