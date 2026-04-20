from fastapi import FastAPI
from routers import auth, catering, retail, agent_router # Added the catering router here
from fastapi.middleware.cors import CORSMiddleware  # <-- Import this
from database import run_migrations

run_migrations()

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
app.include_router(catering.router)
app.include_router(retail.router)
app.include_router(agent_router.router)  # Register the agent router

@app.get("/")
def home():
    return {"message": "Welcome to the Sri Caterers API"}

import uvicorn
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)