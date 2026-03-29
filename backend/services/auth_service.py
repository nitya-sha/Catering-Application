from database import get_db_connection

def get_otp(phone_number: str) -> str:
    """Temporary OTP generator."""
    return "123456"

def process_login(phone_number: str) -> dict:
    """Handles the business logic for logging in or signing up a user."""
    otp = get_otp(phone_number)
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Check if the user exists
    cur.execute("SELECT * FROM USERS WHERE phone_number = ?", (phone_number,))
    user = cur.fetchone()
    
    if user:
        role = user["role"]
        conn.close()
        return {
            "status": "success",
            "message": "Existing user found",
            "is_new_user": False,
            "role": role,
            "otp": otp
        }
    else:
        # User does not exist, create a new record
        default_name = "Guest"
        default_role = "Visitor"
        
        cur.execute("""
            INSERT INTO USERS (name, phone_number, role, is_verified) 
            VALUES (?, ?, ?, ?)
        """, (default_name, phone_number, default_role, False))
        
        conn.commit()
        conn.close()
        
        return {
            "status": "success",
            "message": "New user created",
            "is_new_user": True,
            "role": default_role,
            "otp": otp
        }

def verify_user_otp(phone_number: str) -> dict:
    """Updates the user's verification status to True."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # First, verify the user actually exists
    cur.execute("SELECT * FROM USERS WHERE phone_number = ?", (phone_number,))
    user = cur.fetchone()
    
    if not user:
        conn.close()
        return {
            "status": "error",
            "message": "User not found."
        }
        
    # Update the is_verified flag to True (1)
    cur.execute("""
        UPDATE USERS 
        SET is_verified = 1 
        WHERE phone_number = ?
    """, (phone_number,))
    
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "message": "User successfully verified."
    }

def update_user_profile(phone_number: str, new_name: str) -> dict:
    """Updates the user's name in the database."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Verify the user exists before trying to update
    cur.execute("SELECT * FROM USERS WHERE phone_number = ?", (phone_number,))
    user = cur.fetchone()
    
    if not user:
        conn.close()
        return {
            "status": "error",
            "message": "User not found."
        }
        
    # Update the name
    cur.execute("""
        UPDATE USERS 
        SET name = ? 
        WHERE phone_number = ?
    """, (new_name, phone_number))
    
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "message": "Profile updated successfully.",
        "updated_name": new_name
    }