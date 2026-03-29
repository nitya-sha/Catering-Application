from fastapi import FastAPI
from routers import auth, catering  # Added the catering router here

# Initialize the application
app = FastAPI(title="Sri Caterers Command Center API")

# Register our routers
app.include_router(auth.router)
app.include_router(catering.router)  # Plugged the new URLs into the app

@app.get("/")
def home():
    return {"message": "Welcome to the Sri Caterers API"}