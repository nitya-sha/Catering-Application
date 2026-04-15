from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from security import require_admin, verify_token
from services.retail_service import get_public_retail_catalog, create_retail_order
from services.retail_service import get_user_retail_orders
from services.retail_service import get_user_retail_order_details
from services.retail_service import cancel_user_retail_order
from services.retail_service import add_retail_catalog_item
from services.retail_service import modify_retail_catalog_item


# --- UPDATED: Pydantic Models ---
class CartItem(BaseModel):
    catalog_item_id: int
    quantity: float

class CheckoutRequest(BaseModel):
    delivery_address: str
    cart_items: List[CartItem]
    payment_made: bool = False  # NEW: Defaults to False for Pay Later
    amount_paid: float = 0.0    # NEW: Defaults to 0.0


class RetailItemCreate(BaseModel):
    category: str
    sku_code: str
    item_name: str
    description: Optional[str] = ""
    price: float
    unit_measure: str
    image_base64: Optional[str] = None
    is_available: bool = True

class RetailItemUpdate(BaseModel):
    category: Optional[str] = None
    sku_code: Optional[str] = None
    item_name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    unit_measure: Optional[str] = None
    image_base64: Optional[str] = None
    is_available: Optional[bool] = None



router = APIRouter(prefix="/api/retail", tags=["Retail Storefront"])

@router.get("/catalog")
def fetch_public_catalog():
    """
    API Endpoint to fetch the Sweets and Savouries catalog.
    Items are grouped by category. Unauthenticated public access allowed.
    """
    result = get_public_retail_catalog()
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result["message"]
        )
        
    return result["data"]


@router.post("/checkout")
def checkout_retail_order(request: CheckoutRequest, current_user: dict = Depends(verify_token)):
    """
    API Endpoint to process a Sweets & Savouries order.
    Calculates total cost securely, sets a 5-day delivery date, 
    creates the order, and logs payments if made online.
    LOCKED: Requires a valid user token.
    """
    result = create_retail_order(
        phone_number=current_user["phone_number"],
        delivery_address=request.delivery_address,
        cart_items=[item.model_dump() for item in request.cart_items],
        payment_made=request.payment_made,  # NEW: Pass down payment status
        amount_paid=request.amount_paid     # NEW: Pass down payment amount
    )
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result

@router.get("/my-orders")
def fetch_my_retail_orders(current_user: dict = Depends(verify_token)):
    """
    API Endpoint for the Customer Profile page.
    Fetches the user's retail order history and status.
    LOCKED: Requires a valid user token.
    """
    result = get_user_retail_orders(phone_number=current_user["phone_number"])
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result["data"]

@router.get("/my-orders/{order_id}")
def fetch_retail_order_details(order_id: int, current_user: dict = Depends(verify_token)):
    """
    API Endpoint for the Customer Digital Receipt.
    Fetches the itemized breakdown of a specific order.
    LOCKED: Requires a valid user token and ownership of the order.
    """
    result = get_user_retail_order_details(
        phone_number=current_user["phone_number"], 
        order_id=order_id
    )
    
    # INTERCEPTOR: Handle 404 Not Found specifically for security checks
    if result["status"] == "not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["message"]
        )
    elif result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result["data"]

@router.patch("/my-orders/{order_id}/cancel")
def cancel_retail_order(order_id: int, current_user: dict = Depends(verify_token)):
    """
    API Endpoint to self-cancel an unpaid, newly placed retail order.
    LOCKED: Requires valid user token and ownership.
    """
    result = cancel_user_retail_order(
        phone_number=current_user["phone_number"], 
        order_id=order_id
    )
    
    # INTERCEPTOR: Handle specific error states
    if result["status"] == "not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["message"]
        )
    elif result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result


@router.post("/admin/catalog", dependencies=[Depends(require_admin)])
def create_catalog_item(request: RetailItemCreate):
    """
    API Endpoint to add a new item to the retail storefront.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = add_retail_catalog_item(
        category=request.category,
        sku_code=request.sku_code,
        item_name=request.item_name,
        description=request.description,
        price=request.price,
        unit_measure=request.unit_measure,
        image_base64=request.image_base64,
        is_available=request.is_available
    )
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result

@router.patch("/admin/catalog/{item_id}", dependencies=[Depends(require_admin)])
def edit_catalog_item(item_id: int, request: RetailItemUpdate):
    """
    API Endpoint to partially update an existing storefront item.
    Useful for price changes or toggling availability out-of-stock.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = modify_retail_catalog_item(
        item_id=item_id,
        category=request.category,
        sku_code=request.sku_code,
        item_name=request.item_name,
        description=request.description,
        price=request.price,
        unit_measure=request.unit_measure,
        image_base64=request.image_base64,
        is_available=request.is_available
    )
    
    if result["status"] == "not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["message"]
        )
    elif result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result