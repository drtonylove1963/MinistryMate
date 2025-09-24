from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.config import settings
from app.database.base import get_engine
from app.middleware.tenant import TenantMiddleware
from app.api.v1.router import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.cors_origins_list],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tenant middleware
app.add_middleware(TenantMiddleware)

# Include API routes
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.on_event("startup")
async def startup_event():
    print("Starting up MinistryMate API...")
    print(f"Environment: {settings.ENVIRONMENT}")
    print(f"Debug mode: {settings.DEBUG}")

    # Database migrations are now handled by Docker entrypoint script
    print("Database migrations handled by Docker entrypoint script")

@app.on_event("shutdown")
async def shutdown_event():
    print("Shutting down MinistryMate API...")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

@app.get("/")
async def root():
    return {"message": "MinistryMate API is running", "version": "1.0.0"}

@app.get("/api/v1/health")
async def health_check():
    return {"status": "ok"}

@app.get("/api/v1/health/db")
async def db_health_check():
    """Database-aware health check endpoint"""
    try:
        from app.database.base import get_engine
        from sqlalchemy import text

        # Test database connectivity with a simple query
        engine = get_engine()
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()

            # Check if alembic_version table exists (migrations applied)
            migration_check = conn.execute(text("SELECT to_regclass('public.alembic_version')"))
            migration_table_exists = migration_check.scalar()

            if not migration_table_exists:
                return JSONResponse(
                    status_code=503,
                    content={"status": "error", "database": "connected", "migrations": "missing"}
                )

        return {"status": "ok", "database": "connected", "migrations": "applied"}
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "database": "disconnected", "error": str(e)}
        )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        workers=1
    )