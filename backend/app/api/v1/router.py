from fastapi import APIRouter
from app.api.v1.endpoints import auth, churches, users, members, financial, donations, donors, payments

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["authentication"]
)

api_router.include_router(
    churches.router,
    prefix="/churches",
    tags=["churches"]
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["users"]
)

api_router.include_router(
    members.router,
    prefix="/members",
    tags=["members"]
)

api_router.include_router(
    financial.router,
    prefix="/financial",
    tags=["financial"]
)

api_router.include_router(
    donations.router,
    prefix="/donations",
    tags=["donations"]
)

api_router.include_router(
    donors.router,
    prefix="/donors",
    tags=["donors"]
)

api_router.include_router(
    payments.router,
    prefix="/payments",
    tags=["payments"]
)