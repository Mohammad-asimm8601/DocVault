from fastapi import FastAPI
from app.routers import auth, users, admin

app = FastAPI(
    title="DocVault API",
    description="Document Management System",
    version="1.0.0"
)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)