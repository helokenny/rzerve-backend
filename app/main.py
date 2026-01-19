from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.auth import router as auth_router
from app.api.v1 import users
from app.api.v1 import vendors

# disable automatic trailing-slash redirects and use the exact /api/v1 path
app = FastAPI(redirect_slashes=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # or ["*"] for testing only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/v1")
async def root():
    return {"status": "ok"}

@app.get("/api/v1/")
async def root_slash():
    return {"status": "ok"}

app.include_router(
    auth_router,
    prefix="/api/v1",
)
app.include_router(users.router)
app.include_router(vendors.router)
