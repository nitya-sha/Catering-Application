import jwt
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import hashlib


# In a real production app, keep this string secret and safe!
# Change it to something like this (must be >= 32 characters):
SECRET_KEY = "sri-caterers-super-secure-jwt-secret-key"
ALGORITHM = "HS256"

# This tells FastAPI to look for a "Bearer" token in the request headers
security_scheme = HTTPBearer()


def get_password_hash(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def create_access_token(data: dict):
    """Generates a secure token that expires in 7 days."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security_scheme)):
    """Decodes the token to ensure it is valid and hasn't expired."""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload  # This will contain the user's phone number and role
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Your session has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials.")

def require_admin(payload: dict = Security(verify_token)):
    """An extra layer of security specifically for Admin endpoints."""
    if payload.get("role") != "Admin":
        raise HTTPException(status_code=403, detail="Access denied. Admin privileges required.")
    return payload