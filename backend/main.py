from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, catering

app = FastAPI(title="Sri Caterers Command Center API")

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(catering.router)

@app.get("/")
def home():
    return {"message": "Welcome to the Sri Caterers API"}

import uvicorn
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)