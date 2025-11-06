from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Product(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    price: float
    image: str
    category: str
    stock: int = 100

class CartItemCreate(BaseModel):
    productId: str
    quantity: int = 1

class CartItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    productId: str
    name: str
    description: str
    price: float
    image: str
    quantity: int
    addedAt: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class CartUpdateRequest(BaseModel):
    quantity: int

class CheckoutRequest(BaseModel):
    name: str
    email: str
    cartItems: List[dict]

class CheckoutReceipt(BaseModel):
    orderId: str
    customerName: str
    customerEmail: str
    items: List[dict]
    total: float
    timestamp: str

# Mock products data
MOCK_PRODUCTS = [
    {
        "id": "prod-1",
        "name": "Wireless Headphones",
        "description": "Premium noise-canceling wireless headphones with 30hr battery life",
        "price": 199.99,
        "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&h=500&fit=crop",
        "category": "Electronics",
        "stock": 45
    },
    {
        "id": "prod-2",
        "name": "Smart Watch",
        "description": "Fitness tracking smartwatch with heart rate monitor and GPS",
        "price": 299.99,
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&h=500&fit=crop",
        "category": "Electronics",
        "stock": 30
    },
    {
        "id": "prod-3",
        "name": "Leather Backpack",
        "description": "Vintage leather backpack with laptop compartment",
        "price": 89.99,
        "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=500&fit=crop",
        "category": "Accessories",
        "stock": 60
    },
    {
        "id": "prod-4",
        "name": "Coffee Maker",
        "description": "Automatic drip coffee maker with programmable timer",
        "price": 79.99,
        "image": "https://images.unsplash.com/photo-1517668808822-9ebb02f2a0e6?w=500&h=500&fit=crop",
        "category": "Home",
        "stock": 25
    },
    {
        "id": "prod-5",
        "name": "Yoga Mat",
        "description": "Non-slip eco-friendly yoga mat with carrying strap",
        "price": 34.99,
        "image": "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=500&h=500&fit=crop",
        "category": "Sports",
        "stock": 100
    },
    {
        "id": "prod-6",
        "name": "Desk Lamp",
        "description": "LED desk lamp with adjustable brightness and USB charging port",
        "price": 49.99,
        "image": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=500&h=500&fit=crop",
        "category": "Home",
        "stock": 40
    },
    {
        "id": "prod-7",
        "name": "Running Shoes",
        "description": "Lightweight running shoes with cushioned sole",
        "price": 129.99,
        "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&h=500&fit=crop",
        "category": "Sports",
        "stock": 75
    },
    {
        "id": "prod-8",
        "name": "Bluetooth Speaker",
        "description": "Portable waterproof Bluetooth speaker with 12hr battery",
        "price": 69.99,
        "image": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=500&h=500&fit=crop",
        "category": "Electronics",
        "stock": 55
    }
]

# Routes
@api_router.get("/")
async def root():
    return {"message": "Vibe Commerce API"}

@api_router.get("/products", response_model=List[Product])
async def get_products():
    """Get all available products"""
    return MOCK_PRODUCTS

@api_router.post("/cart", response_model=CartItem)
async def add_to_cart(item: CartItemCreate):
    """Add item to cart"""
    # Find product
    product = next((p for p in MOCK_PRODUCTS if p["id"] == item.productId), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if item already exists in cart
    existing_item = await db.cart.find_one({"productId": item.productId}, {"_id": 0})
    
    if existing_item:
        # Update quantity
        new_quantity = existing_item["quantity"] + item.quantity
        await db.cart.update_one(
            {"productId": item.productId},
            {"$set": {"quantity": new_quantity}}
        )
        existing_item["quantity"] = new_quantity
        return existing_item
    else:
        # Create new cart item
        cart_item = CartItem(
            productId=item.productId,
            name=product["name"],
            description=product["description"],
            price=product["price"],
            image=product["image"],
            quantity=item.quantity
        )
        
        cart_dict = cart_item.model_dump()
        await db.cart.insert_one(cart_dict)
        
        return cart_item

@api_router.get("/cart")
async def get_cart():
    """Get all cart items with total"""
    cart_items = await db.cart.find({}, {"_id": 0}).to_list(1000)
    
    total = sum(item["price"] * item["quantity"] for item in cart_items)
    
    return {
        "items": cart_items,
        "total": round(total, 2),
        "itemCount": len(cart_items)
    }

@api_router.put("/cart/{item_id}")
async def update_cart_item(item_id: str, update: CartUpdateRequest):
    """Update cart item quantity"""
    if update.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")
    
    result = await db.cart.update_one(
        {"id": item_id},
        {"$set": {"quantity": update.quantity}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    updated_item = await db.cart.find_one({"id": item_id}, {"_id": 0})
    return updated_item

@api_router.delete("/cart/{item_id}")
async def remove_from_cart(item_id: str):
    """Remove item from cart"""
    result = await db.cart.delete_one({"id": item_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    return {"message": "Item removed from cart", "id": item_id}

@api_router.post("/checkout", response_model=CheckoutReceipt)
async def checkout(request: CheckoutRequest):
    """Process checkout and generate receipt"""
    if not request.cartItems or len(request.cartItems) == 0:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    # Calculate total
    total = sum(item["price"] * item["quantity"] for item in request.cartItems)
    
    # Generate order ID
    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    
    # Create receipt
    receipt = CheckoutReceipt(
        orderId=order_id,
        customerName=request.name,
        customerEmail=request.email,
        items=request.cartItems,
        total=round(total, 2),
        timestamp=datetime.now(timezone.utc).isoformat()
    )
    
    # Store order in database
    order_dict = receipt.model_dump()
    await db.orders.insert_one(order_dict)
    
    # Clear cart after successful checkout
    await db.cart.delete_many({})
    
    return receipt

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()