from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from services.auth_service import create_new_user, authenticate_user, update_user_name, change_user_password, lookup_customer_by_phone
from security import create_access_token, verify_token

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
    """"API Endpoint to register a new user account. 
    Partially fulfills User Story 13 (Walk-in Order Confirmation) by allowing admin staff to quickly 
    register a walk-in customer's details into the digital system before generating their 
    catering order."""
    
    # Call the service layer to create the user
    result = create_new_user(request.name, request.phone_number, request.password)
    
    # INTERCEPTOR: If user already exists, throw a 400 Bad Request
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=result["message"]
        )
    
    # If successful, immediately log them in by generating a token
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
    
    # INTERCEPTOR: If bad credentials or user not found, throw 401 Unauthorized
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail=result["message"]
        )
    
    # If credentials are correct, generate the token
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
    
    # INTERCEPTOR: Inline validation error -> 400 Bad Request
    if not request.new_name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Name cannot be empty."
        )
        
    result = update_user_name(phone_number, request.new_name)
    
    # INTERCEPTOR: Catch any service-level errors just in case
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
        
    return result

@router.get("/admin/customer-lookup")
def customer_lookup(phone: str, current_user: dict = Depends(verify_token)):
    """Admin-only: look up a customer by phone number to pre-fill walk-in order forms."""
    if current_user.get("role") != "Admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required.")
    result = lookup_customer_by_phone(phone)
    if result["status"] == "not_found":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")
    return result

@router.put("/change-password")
def change_password(request: ChangePasswordRequest, current_user: dict = Depends(verify_token)):
    """API Endpoint to securely change a password. Requires valid JWT."""
    phone_number = current_user.get("phone_number")
    
    # INTERCEPTOR: Inline validation errors -> 400 Bad Request
    if request.current_password == request.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="New password must be different from the old one."
        )
        
    if len(request.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="New password must be at least 6 characters long."
        )

    result = change_user_password(
        phone_number=phone_number, 
        current_password=request.current_password, 
        new_password=request.new_password
    )
    
    # INTERCEPTOR: Catch incorrect password or missing user
    if result["status"] == "error":
        if "incorrect" in result["message"].lower():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail=result["message"]
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail=result["message"]
            )
            
    return result