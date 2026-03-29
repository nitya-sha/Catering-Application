from fastapi import APIRouter
from pydantic import BaseModel
from services.auth_service import process_login, verify_user_otp
from services.auth_service import update_user_profile

# Create a router to group all auth-related endpoints together
router = APIRouter(prefix="/api/auth", tags=["Authentication"])

class LoginRequest(BaseModel):
    phone_number: str

class VerifyOTPRequest(BaseModel):
    phone_number: str
    otp: str  # We ask for the OTP in the payload to match standard frontend flows

class UpdateProfileRequest(BaseModel):
    phone_number: str
    name: str

@router.post("/login")
def login_or_signup(request: LoginRequest):
    """API Endpoint to initiate login or signup via phone number."""
    # Call the business logic function from our services folder
    result = process_login(request.phone_number)
    return result

@router.post("/verify-otp")
def verify_otp(request: VerifyOTPRequest):
    """API Endpoint to verify OTP and update user status."""
    
    # In a production environment, you would first check if request.otp matches 
    # the actual sent OTP. Since our get_otp() is currently returning "123456" statically,
    # we can optionally check it here, or just proceed to update the database.
    if request.otp != "123456":
        return {
            "status": "error",
            "message": "Invalid OTP."
        }
        
    # Call the business logic to update the database
    result = verify_user_otp(request.phone_number)
    return result

@router.put("/update-profile")
def update_profile(request: UpdateProfileRequest):
    """API Endpoint to update user details like their name."""
    
    # Basic validation to ensure the name isn't completely empty
    if not request.name.strip():
        return {
            "status": "error",
            "message": "Name cannot be empty."
        }

    # Call the business logic
    result = update_user_profile(request.phone_number, request.name)
    return result

