from typing import List  # Add this to your imports at the top
from fastapi import APIRouter
from pydantic import BaseModel
from services.catering_service import get_all_functions, process_function_inquiry, submit_catering_estimation
from typing import Dict, Any

# Create a router to group all catering-related endpoints together
router = APIRouter(prefix="/api/catering", tags=["Catering Configuration"])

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

@router.get("/functions")
def fetch_functions():
    """API Endpoint to retrieve the list of all available event functions."""
    
    # Call the business logic
    result = get_all_functions()
    return result

@router.post("/inquiry")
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

@router.post("/submit-estimation")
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