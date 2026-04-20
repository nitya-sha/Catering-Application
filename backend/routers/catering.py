from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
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
    update_catalog_item,
    update_customer_menu,
    update_function_inquiry
)
from services.catering_service import get_analytics_data
from services.catering_service import get_full_catalog
from services.catering_service import get_procurement_details
from services.catering_service import save_procurement_details
from services.catering_service import modify_procurement_details
from services.catering_service import process_catering_lead_payment
from services.catering_service import admin_add_catering_payment
from services.catering_service import process_admin_walk_in_inquiry
from services.catering_service import archive_catering_lead, get_archived_leads



# Create a router to group all catering-related endpoints together
router = APIRouter(prefix="/api/catering", tags=["Catering Configuration"])

# --- 1. Define your strict allowed values ---

# --- Pydantic Model for Admin Walk-ins ---
class AdminWalkInRequest(BaseModel):
    name: str
    phone_number: str
    function_id: int
    dates_of_function: List[str]
# ----------------------------------------

class AdminEstimationRequest(BaseModel):
    lead_id: int
    total_bill_amount: float
    menu_data: Dict[str, Any]
    payment_made: bool
    amount_paid: float
    payment_type: Optional[str] = "Cash" # Admins can specify Cash, UPI, Bank Transfer

class AdminPaymentRequest(BaseModel):
    amount_paid: float
    payment_type: str

class ProcurementRequest(BaseModel):
    shopping_list_text: str
    total_material_cost: float
    delivery_status: str = "Pending"

class ProcurementUpdateRequest(BaseModel):
    shopping_list_text: Optional[str] = None
    total_material_cost: Optional[float] = None
    delivery_status: Optional[str] = None

class LeadStatus(str, Enum):
    NEW_LEAD = "New Lead"
    LOST = "Lost"
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"
    COMPLETED = "Completed"

# --- 2. Update the Pydantic Models ---
class UpdateStatusRequest(BaseModel):
    status: LeadStatus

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
    image_base64: str = None

class InquiryRequest(BaseModel):
    phone_number: str
    function_id: int
    dates_of_function: List[str]  # e.g., ["2026-06-15", "2026-06-16"]

class EstimationRequest(BaseModel):
    lead_id: int
    total_bill_amount: float
    menu_data: Dict[str, Any]
    payment_made: bool
    amount_paid: float = 0.0

class UpdateMenuRequest(BaseModel):
    total_bill_amount: float
    menu_data: Dict[str, Any]


class CateringPaymentRequest(BaseModel):
    amount_paid: float
    payment_type: str = "Gateway Payment"  # or "Cash on Delivery"

# --- Endpoints ---

@router.get("/functions", dependencies=[Depends(verify_token)])
def fetch_functions():
    """API Endpoint to retrieve the list of all available event functions."""
    result = get_all_functions()
    
    # Intercept errors just in case, though this is primarily a read-only endpoint.
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result.get("message", "An error occurred fetching functions.")
        )
    return result

@router.post("/inquiry", dependencies=[Depends(verify_token)])
def submit_inquiry(request: InquiryRequest):
    """
    API Endpoint to check multi-date availability, generate a lead, and fetch the pre-configured menu. 
    Fulfills User Story 1 (Online Catering Cost Estimation) by returning the data required for instant frontend 
    cost calculation, and Partially fulfills User Story 13 (Walk-in Order Confirmation) by allowing staff to 
    digitally initiate an order for an in-person customer.
    """
    result = process_function_inquiry(
        phone_number=request.phone_number,
        function_id=request.function_id,
        dates_list=request.dates_of_function
    )
    
    # INTERCEPTOR: Map specific service layer responses to HTTP status codes
    if result["status"] == "error":
        if "not found" in result["message"].lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
        else:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    elif result["status"] == "warning":
        # 400 Bad Request is appropriate for business rule violations (like the 15-day rule)
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    elif result["status"] == "unavailable":
        # 409 Conflict is the standard for scheduling conflicts
         raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=result["message"])
         
    return result

@router.post("/submit-estimation", dependencies=[Depends(verify_token)])
def submit_estimation(request: EstimationRequest):
    """
    API Endpoint to convert a Lead into an official Order. Fulfills User Story 1 (Online Catering Cost Estimation) by 
    permanently recording the finalized budget and menu. Fulfills User Story 5 (Menu Change Version Control) by establishing 
    'Version 1' of the menu history, and Partially fulfills User Story 13 for confirming physical walk-in bookings.
    """
    # INTERCEPTOR: Inline Validation -> 400 Bad Request
    if request.payment_made and request.amount_paid <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Amount paid must be greater than zero if a payment was made."
        )

    result = submit_catering_estimation(
        lead_id=request.lead_id,
        total_bill_amount=request.total_bill_amount,
        menu_data=request.menu_data,
        payment_made=request.payment_made,
        amount_paid=request.amount_paid
    )
    
    # INTERCEPTOR: Service layer errors (like 'order already created') -> 400 Bad Request
    if result["status"] == "error":
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result["message"]
        )
        
    return result

@router.get("/admin/leads", dependencies=[Depends(require_admin)])
def fetch_admin_dashboard_leads():
    """
    API Endpoint to retrieve all inquiries and orders for the Admin Dashboard. 
    Fulfills User Story 4 (Centralized Lead Tracking) by providing a single digital source of truth for 
    all customer follow-ups, and Fulfills User Story 6 (Event Load Visibility) by exposing start and end dates 
    to help planners organize kitchen logistics and manpower.
    """
    result = get_all_admin_leads()
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result.get("message", "An error occurred fetching leads.")
        )
    return result

@router.get("/my-orders")
def fetch_user_orders(current_user: dict = Depends(verify_token)):
    """
    API Endpoint for the Customer's "My Orders" page.
    Automatically identifies the user via their JWT token.
    """
    phone_number = current_user.get("phone_number")
    result = get_user_leads(phone_number)
    
    if result["status"] == "error":
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result.get("message", "An error occurred fetching your orders.")
        )
    return result

@router.put("/leads/{lead_id}/status", dependencies=[Depends(require_admin)])
def update_status(lead_id: int, request: UpdateStatusRequest):
    """
    API Endpoint for Admins to manually update the pipeline status of a specific order. 
    Fulfills User Story 4 (Centralized Lead Tracking) by allowing the team to accurately 
    track the lifecycle of an enquiry (e.g., from 'New Lead' to 'Confirmed' or 'Lost') so no 
    potential customer is missed.
    """
    status_string = request.status.value
    result = update_lead_status(lead_id, status_string)
    
    # INTERCEPTOR: Handle missing leads (404) or database errors (400)
    if result["status"] == "error":
        if "not found" in result["message"].lower():
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
        else:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
             
    return result

@router.put("/leads/{lead_id}/menu", dependencies=[Depends(require_admin)])
def update_menu(lead_id: int, request: UpdateMenuRequest):
    """
    API Endpoint for Admins to edit a customer's menu and dynamically update the total bill. 
    Fulfills User Story 5 (Menu Change Version Control) by automatically incrementing the version number (Version 2, 3, etc.) 
    instead of overwriting data, avoiding confusion and last-minute preparation errors.
    """
    # INTERCEPTOR: Inline Validation -> 400 Bad Request
    if request.total_bill_amount < 0:
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Total bill amount cannot be negative."
        )
        
    if not request.menu_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Menu data cannot be empty."
        )

    result = update_lead_menu(
        lead_id=lead_id, 
        total_bill_amount=request.total_bill_amount, 
        menu_data=request.menu_data
    )
    
    # INTERCEPTOR: Handle missing orders (404) or database errors (400)
    if result["status"] == "error":
         if "not found" in result["message"].lower():
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
         else:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
             
    return result

@router.delete("/orders/{order_id}", dependencies=[Depends(require_admin)])
def delete_order(order_id: int):
    """
    API Endpoint for Admins to delete a confirmed order.
    This will wipe the order and menu versions, and mark the lead as Cancelled.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = delete_catering_order(order_id)
    
    # INTERCEPTOR: Handle missing orders (404) or database errors (400)
    if result["status"] == "error":
         if "not found" in result["message"].lower():
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
         else:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
             
    return result

@router.delete("/my-orders/{order_id}")
def cancel_my_order(order_id: int, current_user: dict = Depends(verify_token)):
    """
    API Endpoint for a Customer to cancel their own active order.
    LOCKED: Users can only delete orders associated with their own secure token.
    """
    phone_number = current_user.get("phone_number")
    result = cancel_user_order(phone_number, order_id)
    
    # INTERCEPTOR: Handle permission issues (403), missing orders (404), or database errors (400)
    if result["status"] == "error":
        if "permission" in result["message"].lower() or "not found" in result["message"].lower():
            # If they don't own it or it's missing, tell them they can't access it.
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=result["message"])
        else:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
             
    return result

@router.post("/catalog", dependencies=[Depends(require_admin)])
def create_item(request: NewItemRequest):
    """Adds a new item to the Sri Caterers catalog. Admin only."""
    result = add_menu_item(request.model_dump())
    
    if result["status"] == "error":
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result["message"]
        )
    return result

@router.patch("/catalog/{item_id}", dependencies=[Depends(require_admin)])
def update_item(item_id: int, request: UpdateItemRequest):
    """
    Updates item details like availability or price. 
    Only sends the fields that need to change. Admin only.
    """
    update_data = request.model_dump(exclude_unset=True)
    
    # INTERCEPTOR: Inline Validation -> 400 Bad Request
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="No fields provided for update."
        )
        
    result = update_catalog_item(item_id, update_data)
    
    # INTERCEPTOR: Handle missing items (404) or database errors (400)
    if result["status"] == "error":
         if "not found" in result["message"].lower():
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
         else:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
             
    return result

@router.get("/analytics", dependencies=[Depends(require_admin)])
def fetch_analytics():
    """
    API Endpoint to fetch monthly revenue and enquiry trends for the Analytics Dashboard.
    Fulfills User Story 12 (Financial Reporting for Owner).
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = get_analytics_data()
    
    # INTERCEPTOR: Catch database errors
    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result.get("message")
        )
        
    # Return JUST the data dictionary so it perfectly matches the requested JSON structure
    return result["data"]


@router.get("/catalog", dependencies=[Depends(verify_token)])
def fetch_catalog():
    """
    API Endpoint to fetch the entire dynamic menu catalog.
    Used by Admins for Menu Management and by Users for editing existing orders.
    LOCKED: Requires a valid user token (Visitor or Admin).
    """
    result = get_full_catalog()
    
    # INTERCEPTOR: Catch database errors
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result["message"]
        )
        
    return result


@router.get("/orders/{order_id}/procurement", dependencies=[Depends(require_admin)])
def fetch_procurement_details(order_id: int):
    """
    API Endpoint to fetch saved procurement details for an order.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = get_procurement_details(order_id)
    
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
        
    return result["data"]

@router.post("/orders/{order_id}/procurement", dependencies=[Depends(require_admin)])
def save_procurement(order_id: int, request: ProcurementRequest):
    """
    API Endpoint to create or update the raw material shopping list.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = save_procurement_details(
        order_id=order_id,
        shopping_list_text=request.shopping_list_text,
        total_material_cost=request.total_material_cost,
        delivery_status=request.delivery_status
    )
    
    # INTERCEPTOR: Catch specific database or validation errors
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

@router.put("/orders/{order_id}/procurement", dependencies=[Depends(require_admin)])
def update_procurement(order_id: int, request: ProcurementUpdateRequest):
    """
    API Endpoint to perform a partial or full update on a procurement list.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = modify_procurement_details(
        order_id=order_id,
        shopping_list_text=request.shopping_list_text,
        total_material_cost=request.total_material_cost,
        delivery_status=request.delivery_status
    )
    
    # INTERCEPTOR: Catch specific database or validation errors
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

@router.post("/leads/{lead_id}/pay")
def pay_for_catering_lead(lead_id: int, request: CateringPaymentRequest, current_user: dict = Depends(verify_token)):
    """
    API Endpoint to process a delayed payment for a catering inquiry.
    Upgrades the lead status to 'Confirmed'.
    LOCKED: Requires a valid user token and ownership of the lead.
    """
    result = process_catering_lead_payment(
        phone_number=current_user["phone_number"],
        lead_id=lead_id,
        amount_paid=request.amount_paid,
        payment_type=request.payment_type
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


@router.get("/admin/leads/archived", dependencies=[Depends(require_admin)])
def fetch_archived_leads():
    """Returns all archived catering leads for the admin Archive tab."""
    result = get_archived_leads()
    if result["status"] == "error":
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result["message"])
    return result


@router.patch("/leads/{lead_id}/archive", dependencies=[Depends(require_admin)])
def archive_lead(lead_id: int):
    """Soft-deletes a catering lead by marking it Archived (hidden from dashboard)."""
    result = archive_catering_lead(lead_id)
    if result["status"] == "not_found":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
    if result["status"] == "error":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    return result


@router.post("/admin/leads/{lead_id}/payment", dependencies=[Depends(require_admin)])
def admin_log_catering_payment(lead_id: int, request: AdminPaymentRequest):
    """
    API Endpoint for Admins to manually log catering installments/payments.
    Auto-upgrades pending leads to 'Confirmed'.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = admin_add_catering_payment(
        lead_id=lead_id,
        amount_paid=request.amount_paid,
        payment_type=request.payment_type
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

@router.put("/my-leads/{lead_id}/menu")
def update_my_menu(lead_id: int, request: UpdateMenuRequest, current_user: dict = Depends(verify_token)):
    """
    API Endpoint for customers to edit their own menu.
    Parses the JSON event_details to enforce the 15-day freeze.
    LOCKED: Requires valid user token.
    """
    if request.total_bill_amount < 0:
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Total bill amount cannot be negative."
        )
        
    if not request.menu_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Menu data cannot be empty."
        )

    result = update_customer_menu(
        phone_number=current_user["phone_number"],
        lead_id=lead_id, 
        total_bill_amount=request.total_bill_amount, 
        menu_data=request.menu_data
    )
    
    if result["status"] == "not_found":
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
    elif result["status"] == "error":
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
             
    return result


@router.post("/admin/inquiry", dependencies=[Depends(require_admin)])
def create_admin_walk_in_inquiry(request: AdminWalkInRequest):
    """
    API Endpoint for Admins to create leads for walk-in customers.
    Auto-registers new customers and bypasses the 15-day restriction.
    LOCKED: Only users with a valid Admin token can access this.
    """
    result = process_admin_walk_in_inquiry(
        name=request.name,
        phone_number=request.phone_number,
        function_id=request.function_id,
        dates_list=request.dates_of_function
    )
    
    if result["status"] == "unavailable":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=result["message"]
        )
    elif result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result


@router.post("/admin/submit-estimation", dependencies=[Depends(require_admin)])
def admin_submit_lead_estimation(request: AdminEstimationRequest):
    """
    API Endpoint for Admins to submit an estimation/menu for a customer.
    Creates the Order, saves Menu Version 1, and logs payment if provided.
    LOCKED: Only users with a valid Admin token can access this.
    """
    # Quick validation
    if request.total_bill_amount < 0 or request.amount_paid < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Amounts cannot be negative."
        )

    result = submit_catering_estimation(
        lead_id=request.lead_id,
        total_bill_amount=request.total_bill_amount,
        menu_data=request.menu_data,
        payment_made=request.payment_made,
        amount_paid=request.amount_paid,
        payment_type=request.payment_type
    )
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result


@router.put("/leads/{lead_id}", dependencies=[Depends(verify_token)])
def update_inquiry(lead_id: int, request: InquiryRequest):
    """
    API Endpoint to update an existing lead's dates or function type.
    Re-runs availability checks and returns the appropriate pre-configured menu.
    """
    result = update_function_inquiry(
        lead_id=lead_id,
        phone_number=request.phone_number,
        function_id=request.function_id,
        dates_list=request.dates_of_function
    )
    
    # INTERCEPTOR: Map specific service layer responses to HTTP status codes
    if result["status"] == "error":
        if "not found" in result["message"].lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result["message"])
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    elif result["status"] == "warning":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    elif result["status"] == "unavailable":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=result["message"])
         
    return result