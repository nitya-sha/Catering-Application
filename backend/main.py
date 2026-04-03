from fastapi import FastAPI
from routers import auth, catering  # Added the catering router here
from fastapi.middleware.cors import CORSMiddleware  # <-- Import this

# Initialize the application
app = FastAPI(title="Sri Caterers Command Center API")


# ==========================================
# CORS CONFIGURATION (Open the gates for testing)
# ==========================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # The "*" means allow requests from ANY frontend
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE)
    allow_headers=["*"],  # Allow all headers (Crucial for our JWT Authorization header!)
)

# Register our routers
app.include_router(auth.router)
app.include_router(catering.router)  # Plugged the new URLs into the app

@app.get("/")
def home():
    return {"message": "Welcome to the Sri Caterers API"}