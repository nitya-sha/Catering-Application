from typing import List  # Add this to your imports at the top
from fastapi import APIRouter, Depends
from security import require_admin, verify_token
from pydantic import BaseModel
from enum import Enum
from services.catering_service import (
    get_all_functions, 
    process_function_inquiry, 
    submit_catering_estimation,
    get_all_admin_leads,
    get_user_leads,
    update_lead_status,
    update_lead_menu,
    cancel_user_order, 
    delete_catering_order,
    add_menu_item,
    update_catalog_item
)
from typing import Dict, Any

# Create a router to group all catering-related endpoints together
router = APIRouter(prefix="/api/catering", tags=["Catering Configuration"])


# --- 1. Define your strict allowed values ---
class LeadStatus(str, Enum):
    NEW_LEAD = "New Lead"
    LOST = "Lost"
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"
    COMPLETED = "Completed"

# --- 2. Update the Pydantic Model ---
class UpdateStatusRequest(BaseModel):
    status: LeadStatus  # Now it strictly expects one of the Enum values


class NewItemRequest(BaseModel):
    item_name: str
    course_category: str
    sub_category: str = ""
    price: float = 0.0
    is_mandatory: bool = False
    is_available: bool = True

class UpdateItemRequest(BaseModel):
    # All fields are optional for PATCH
    item_name: str = None
    course_category: str = None
    sub_category: str = None
    price: float = None
    is_mandatory: bool = None
    is_available: bool = None

class InquiryRequest(BaseModel):
    phone_number: str
    function_id: int
    dates_of_function: List[str]  # e.g., ["2026-06-15", "2026-06-16"]

class EstimationRequest(BaseModel):
    lead_id: int
    total_bill_amount: float
    menu_data: Dict[str, Any]  # This tells FastAPI to accept any valid JSON object here
    payment_made: bool
    amount_paid: float = 0.0   # Defaults to 0 if not provided

class UpdateMenuRequest(BaseModel):
    total_bill_amount: float
    menu_data: Dict[str, Any]

@router.get("/functions", dependencies=[Depends(verify_token)])
def fetch_functions():
    """API Endpoint to retrieve the list of all available event functions."""
    
    # Call the business logic
    result = get_all_functions()
    return result

@router.post("/inquiry", dependencies=[Depends(verify_token)])
def submit_inquiry(request: InquiryRequest):
    """
    API Endpoint to check multi-date availability, generate a lead, 
    and fetch the pre-configured menu for the requested function.
    """
    result = process_function_inquiry(
        phone_number=request.phone_number,
        function_id=request.function_id,
        dates_list=request.dates_of_function
    )
    return result

@router.post("/submit-estimation", dependencies=[Depends(verify_token)])
def submit_estimation(request: EstimationRequest):
    """
    API Endpoint to convert a Lead into an Order, save the Version 1 menu 
    (including headcount, dates, address), and log payments.
    """
    # Basic validation to prevent logic errors
    if request.payment_made and request.amount_paid <= 0:
        return {"status": "error", "message": "Amount paid must be greater than zero if a payment was made."}

    result = submit_catering_estimation(
        lead_id=request.lead_id,
        total_bill_amount=request.total_bill_amount,
        menu_data=request.menu_data,
        payment_made=request.payment_made,
        amount_paid=request.amount_paid
    )
    return result

@router.get("/admin/leads", dependencies=[Depends(require_admin)])
def fetch_admin_dashboard_leads():
    """
    API Endpoint for the Admin Dashboard.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = get_all_admin_leads()
    return result

@router.get("/my-orders")
def fetch_user_orders(current_user: dict = Depends(verify_token)):
    """
    API Endpoint for the Customer's "My Orders" page.
    Automatically identifies the user via their JWT token.
    """
    # Extract the phone number securely from the verified token
    phone_number = current_user.get("phone_number")
    
    # Call the service layer
    result = get_user_leads(phone_number)
    return result

@router.put("/leads/{lead_id}/status", dependencies=[Depends(require_admin)])
def update_status(lead_id: int, request: UpdateStatusRequest):
    """
    API Endpoint for Admins to update the pipeline status of an order.
    LOCKED: Only users with a valid Admin token can access this.
    """
    # 1. Pydantic already validated the status, so we skip manual checks!
    
    # 2. Extract the string value from the Enum and send it to the database
    status_string = request.status.value
    
    # 3. Call the service layer
    result = update_lead_status(lead_id, status_string)
    return result

@router.put("/leads/{lead_id}/menu", dependencies=[Depends(require_admin)])
def update_menu(lead_id: int, request: UpdateMenuRequest):
    """
    API Endpoint for Admins to edit a customer's menu and update the total cost.
    This creates a new version history record in the database.
    LOCKED: Only users with a valid Admin token can access this.
    """
    # Basic validation
    if request.total_bill_amount < 0:
        return {"status": "error", "message": "Total bill amount cannot be negative."}
        
    if not request.menu_data:
        return {"status": "error", "message": "Menu data cannot be empty."}

    # Call the service layer
    result = update_lead_menu(
        lead_id=lead_id, 
        total_bill_amount=request.total_bill_amount, 
        menu_data=request.menu_data
    )
    return result


@router.delete("/orders/{order_id}", dependencies=[Depends(require_admin)])
def delete_order(order_id: int):
    """
    API Endpoint for Admins to delete a confirmed order.
    This will wipe the order and menu versions, and mark the lead as Cancelled.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = delete_catering_order(order_id)
    return result

@router.delete("/my-orders/{order_id}")
def cancel_my_order(order_id: int, current_user: dict = Depends(verify_token)):
    """
    API Endpoint for a Customer to cancel their own active order.
    LOCKED: Users can only delete orders associated with their own secure token.
    """
    # Extract the user's secure identity
    phone_number = current_user.get("phone_number")
    
    # Call the secure service layer
    result = cancel_user_order(phone_number, order_id)
    return result

@router.post("/catalog", dependencies=[Depends(require_admin)])
def create_item(request: NewItemRequest):
    """Adds a new item to the Sri Caterers catalog. Admin only."""
    return add_menu_item(request.model_dump())

@router.patch("/catalog/{item_id}", dependencies=[Depends(require_admin)])
def update_item(item_id: int, request: UpdateItemRequest):
    """
    Updates item details like availability or price. 
    Only sends the fields that need to change. Admin only.
    """
    # Clean the dictionary to remove None values
    update_data = request.model_dump(exclude_unset=True)
    return update_catalog_item(item_id, update_data)