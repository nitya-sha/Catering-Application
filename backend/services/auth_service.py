import hashlib
from database import get_db_connection

def hash_password(password: str) -> str:
    """Hashes the password using SHA-256 to match the database initialization."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()



def create_new_user(name: str, phone_number: str, password: str) -> dict:
    """Handles the business logic for signing up a new user."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Check if the user already exists
    cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
    if cur.fetchone():
        conn.close()
        return {
            "status": "error",
            "message": "An account with this phone number already exists. Please log in."
        }
        
    # 2. Hash the password and create the user
    hashed_pw = hash_password(password)
    default_role = "Visitor"
    
    # We set is_verified to 1 by default since we aren't doing OTP anymore
    cur.execute("""
        INSERT INTO USERS (name, phone_number, role, password_hash, is_verified) 
        VALUES (?, ?, ?, ?, 1)
    """, (name, phone_number, default_role, hashed_pw))
    
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "message": "Account created successfully.",
        "role": default_role
    }

def authenticate_user(phone_number: str, password: str) -> dict:
    """Handles the business logic for validating a user's login credentials."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM USERS WHERE phone_number = ?", (phone_number,))
    user = cur.fetchone()
    conn.close()
    
    # 1. Check if user exists
    if not user:
        return {
            "status": "error",
            "message": "User not found. Please sign up."
        }
        
    # 2. Verify the password
    input_hash = hash_password(password)
    if user["password_hash"] != input_hash:
        return {
            "status": "error",
            "message": "Incorrect password. Please try again."
        }
        
    # 3. Success! Return the role for the token payload
    return {
        "status": "success",
        "message": "Login successful.",
        "role": user["role"],
        "name": user["name"]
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


def update_user_name(phone_number: str, new_name: str) -> dict:
    """Updates the user's name based on their secure token identity."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("UPDATE USERS SET name = ? WHERE phone_number = ?", (new_name, phone_number))
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "message": "Profile updated successfully.",
        "new_name": new_name
    }

def change_user_password(phone_number: str, current_password: str, new_password: str) -> dict:
    """Safely updates a password by verifying the old one first."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Fetch current user data
    cur.execute("SELECT password_hash FROM USERS WHERE phone_number = ?", (phone_number,))
    user = cur.fetchone()
    
    if not user:
        conn.close()
        return {"status": "error", "message": "User not found."}
        
    # 2. Verify the current password matches the database
    if user["password_hash"] != hash_password(current_password):
        conn.close()
        return {"status": "error", "message": "Current password is incorrect."}
        
    # 3. Hash the new password and update
    new_hashed_pw = hash_password(new_password)
    cur.execute("UPDATE USERS SET password_hash = ? WHERE phone_number = ?", (new_hashed_pw, phone_number))
    
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "message": "Password changed successfully."
    }


def lookup_customer_by_phone(phone_number: str) -> dict:
    """Looks up a customer by phone number and returns their name and last delivery address."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT u.name, u.phone_number,
                   (SELECT o.delivery_address FROM RETAIL_ORDERS o
                    WHERE o.user_id = u.id ORDER BY o.created_at DESC LIMIT 1) AS last_address
            FROM USERS u
            WHERE u.phone_number = ? AND u.role != 'admin'
        """, (phone_number,))
        row = cur.fetchone()
        if not row:
            return {"status": "not_found"}
        return {
            "status": "found",
            "name": row["name"],
            "phone_number": row["phone_number"],
            "last_address": row["last_address"] or "",
        }
    finally:
        conn.close()
