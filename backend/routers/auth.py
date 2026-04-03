from pydantic import BaseModel
from services.auth_service import create_new_user, authenticate_user, update_user_name, change_user_password
from services.auth_service import update_user_profile
from security import create_access_token
from fastapi import APIRouter, Depends
from security import require_admin, verify_token
# Create a router to group all auth-related endpoints together
router = APIRouter(prefix="/api/auth", tags=["Authentication"])

class SignupRequest(BaseModel):
    name: str
    phone_number: str
    password: str

class LoginRequest(BaseModel):
    phone_number: str
    password: str

class UpdateNameRequest(BaseModel):
    new_name: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

@router.post("/signup")
def signup(request: SignupRequest):
    """API Endpoint to register a new user."""
    # Call the service layer to create the user
    result = create_new_user(request.name, request.phone_number, request.password)
    
    # If successful, immediately log them in by generating a token
    if result["status"] == "success":
        token_data = {
            "phone_number": request.phone_number,
            "role": result["role"]
        }
        result["access_token"] = create_access_token(token_data)
        result["token_type"] = "bearer"
        
    return result

@router.post("/login")
def login(request: LoginRequest):
    """API Endpoint to authenticate an existing user."""
    # Call the service layer to check credentials
    result = authenticate_user(request.phone_number, request.password)
    
    # If credentials are correct, generate the token
    if result["status"] == "success":
        token_data = {
            "phone_number": request.phone_number,
            "role": result["role"]
        }
        result["access_token"] = create_access_token(token_data)
        result["token_type"] = "bearer"
        
    return result

@router.put("/update-profile")
def update_profile(request: UpdateNameRequest, current_user: dict = Depends(verify_token)):
    """API Endpoint to update the user's name. Requires valid JWT."""
    
    # We extract the phone number directly from the verified token
    phone_number = current_user.get("phone_number")
    
    if not request.new_name.strip():
        return {"status": "error", "message": "Name cannot be empty."}
        
    result = update_user_name(phone_number, request.new_name)
    return result

@router.put("/change-password")
def change_password(request: ChangePasswordRequest, current_user: dict = Depends(verify_token)):
    """API Endpoint to securely change a password. Requires valid JWT."""
    
    phone_number = current_user.get("phone_number")
    
    # Basic validation
    if request.current_password == request.new_password:
        return {"status": "error", "message": "New password must be different from the old one."}
        
    if len(request.new_password) < 6:
        return {"status": "error", "message": "New password must be at least 6 characters long."}

    result = change_user_password(
        phone_number=phone_number, 
        current_password=request.current_password, 
        new_password=request.new_password
    )
    return result

