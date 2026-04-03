from typing import List  # Add this to your imports at the top
from fastapi import APIRouter, Depends
from security import require_admin, verify_token
from pydantic import BaseModel
from services.catering_service import (
    get_all_functions, 
    process_function_inquiry, 
    submit_catering_estimation,
    get_all_admin_leads,
    get_user_leads,
    update_lead_status,
    update_lead_menu
)
from typing import Dict, Any

# Create a router to group all catering-related endpoints together
router = APIRouter(prefix="/api/catering", tags=["Catering Configuration"])


class UpdateStatusRequest(BaseModel):
    status: str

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
    # 1. Enforce strict status categories to prevent dirty data
    allowed_statuses = ["New Lead", "Estimation Submitted", "Pending", "Confirmed", "Completed", "Cancelled"]
    
    if request.status not in allowed_statuses:
        return {
            "status": "error", 
            "message": f"Invalid status. Must be one of: {', '.join(allowed_statuses)}"
        }

    # 2. Call the service layer
    result = update_lead_status(lead_id, request.status)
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