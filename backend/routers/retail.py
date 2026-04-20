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
from services.retail_service import get_all_retail_orders_admin
from services.retail_service import create_production_batch
from services.retail_service import (
    get_all_production_batches,
    get_production_batch_details,
    update_production_batch_status,
    update_batch_procurement,
)
from services.retail_service import get_user_delivery_addresses
from services.retail_service import log_retail_payment, get_all_retail_catalog_admin, log_retail_payment_admin
from services.retail_service import update_retail_order_status
from services.retail_service import (
    archive_retail_order, get_archived_retail_orders,
    get_retail_order_details_admin, create_retail_order_admin,
)

# --- Pydantic Model for Batch Creation ---

class BatchStatusUpdateRequest(BaseModel):
    status: str

class BatchProcurementUpdateRequest(BaseModel):
    chef_shopping_list: str = ""
    total_batch_cost: float = 0.0

class ProductionBatchRequest(BaseModel):
    start_date: str  # Format: YYYY-MM-DD
    end_date: str    # Format: YYYY-MM-DD
    target_delivery_date: str # Format: YYYY-MM-DD
    total_batch_cost: float = 0.0


# --- UPDATED: Pydantic Models ---
class CartItem(BaseModel):
    catalog_item_id: int
    quantity: float

class CheckoutRequest(BaseModel):
    delivery_address: str
    cart_items: List[CartItem]
    payment_made: bool = False  # NEW: Defaults to False for Pay Later
    amount_paid: float = 0.0    # NEW: Defaults to 0.0


class RetailPaymentRequest(BaseModel):
    amount_paid: float
    payment_type: str = "Gateway Payment"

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


@router.post("/my-orders/{order_id}/pay")
def pay_retail_order(order_id: int, request: RetailPaymentRequest, current_user: dict = Depends(verify_token)):
    """
    Logs a payment for a retail order. Used for testing until a real payment
    gateway is integrated.
    """
    result = log_retail_payment(
        phone_number=current_user["phone_number"],
        order_id=order_id,
        amount_paid=request.amount_paid,
        payment_type=request.payment_type
    )
    if result["status"] == "error":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    return result


@router.post("/admin/orders/{order_id}/pay", dependencies=[Depends(require_admin)])
def admin_log_retail_payment(order_id: int, request: RetailPaymentRequest):
    """Admin endpoint to log a payment for any retail order (e.g. cash on delivery)."""
    result = log_retail_payment_admin(
        order_id=order_id,
        amount_paid=request.amount_paid,
        payment_type=request.payment_type,
    )
    if result["status"] == "not_found":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
    if result["status"] == "error":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    return result


class RetailStatusUpdateRequest(BaseModel):
    status: str


class RetailWalkInRequest(BaseModel):
    name: str
    phone_number: str
    delivery_address: str
    cart_items: List[CartItem]
    payment_made: bool = False
    amount_paid: float = 0.0
    delivery_date: Optional[str] = None


@router.patch("/admin/orders/{order_id}/status", dependencies=[Depends(require_admin)])
def update_order_status(order_id: int, request: RetailStatusUpdateRequest):
    """Admin: update the fulfillment status of a retail order."""
    result = update_retail_order_status(order_id, request.status)
    if result["status"] == "not_found":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
    if result["status"] == "error":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    return result


@router.get("/admin/catalog", dependencies=[Depends(require_admin)])
def fetch_admin_catalog():
    """Returns ALL retail catalog items (incl. unavailable) for admin management."""
    result = get_all_retail_catalog_admin()
    if result["status"] == "error":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    return result["data"]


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

@router.get("/admin/orders/archived", dependencies=[Depends(require_admin)])
def fetch_archived_retail_orders():
    """Returns all archived retail orders for the admin Archive tab."""
    result = get_archived_retail_orders()
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    return result["data"]


@router.get("/admin/orders/{order_id}/details", dependencies=[Depends(require_admin)])
def fetch_retail_order_details_admin(order_id: int):
    """Admin: full itemized order details for invoice generation."""
    result = get_retail_order_details_admin(order_id)
    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail=result["message"])
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result["data"]


@router.patch("/admin/orders/{order_id}/archive", dependencies=[Depends(require_admin)])
def archive_order(order_id: int):
    """Soft-deletes a retail order (hides it from active dashboard)."""
    result = archive_retail_order(order_id)
    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail=result["message"])
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/admin/walkin", dependencies=[Depends(require_admin)])
def retail_walk_in_order(request: RetailWalkInRequest):
    """Admin: create a retail order on behalf of a walk-in customer."""
    result = create_retail_order_admin(
        name=request.name,
        phone_number=request.phone_number,
        delivery_address=request.delivery_address,
        cart_items=[item.model_dump() for item in request.cart_items],
        payment_made=request.payment_made,
        amount_paid=request.amount_paid,
        delivery_date=request.delivery_date,
    )
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.get("/admin/orders", dependencies=[Depends(require_admin)])
def view_all_retail_orders(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status_filter: Optional[str] = None
):
    """
    API Endpoint for the Admin Orders Dashboard.
    Supports filtering via query parameters: ?start_date=YYYY-MM-DD&status_filter=Pending
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = get_all_retail_orders_admin(
        start_date=start_date,
        end_date=end_date,
        status_filter=status_filter
    )
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result["data"]

@router.post("/admin/production-batches", dependencies=[Depends(require_admin)])
def create_retail_batch(request: ProductionBatchRequest):
    """
    API Endpoint for Admins to group orders into a production batch.
    Cascades delivery dates to users and returns an aggregated Chef's List.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = create_production_batch(
        start_date=request.start_date,
        end_date=request.end_date,
        target_delivery_date=request.target_delivery_date,
        total_batch_cost=request.total_batch_cost
    )
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result

@router.get("/admin/production-batches", dependencies=[Depends(require_admin)])
def view_all_batches(status_filter: Optional[str] = None):
    """API for Kitchen/Admin to view a high-level list of all batches."""
    result = get_all_production_batches(status_filter)
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result["data"]

@router.get("/admin/production-batches/{batch_id}", dependencies=[Depends(require_admin)])
def view_batch_details(batch_id: int):
    """API for the Chef to view the exact ingredients and shopping list."""
    result = get_production_batch_details(batch_id)
    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail=result["message"])
    elif result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result["data"]

@router.patch("/admin/production-batches/{batch_id}/status", dependencies=[Depends(require_admin)])
def update_batch_status_endpoint(batch_id: int, request: BatchStatusUpdateRequest):
    """API to update a batch status and cascade the update to the customers."""
    result = update_production_batch_status(batch_id, request.status)
    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail=result["message"])
    elif result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@router.patch("/admin/production-batches/{batch_id}/procurement", dependencies=[Depends(require_admin)])
def update_batch_procurement_endpoint(batch_id: int, request: BatchProcurementUpdateRequest):
    """API for the Chef to save or update the shopping list and procurement cost for a batch."""
    result = update_batch_procurement(batch_id, request.chef_shopping_list, request.total_batch_cost)
    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail=result["message"])
    elif result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@router.get("/my-addresses")
def fetch_my_past_addresses(current_user: dict = Depends(verify_token)):
    """
    API Endpoint to fetch a unique list of a user's past delivery addresses.
    Used to populate the checkout address dropdown.
    LOCKED: Requires valid user token.
    """
    result = get_user_delivery_addresses(current_user["phone_number"])
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result["message"]
        )
        
    return result["data"]