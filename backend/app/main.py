"""
FastAPI application for REVIVE AI - Revenue Recovery Platform.
Main entry point for the backend service.
"""

import sys
import time
from collections import defaultdict
from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import get_settings
from app.database.database import init_db
from app.api import health, customers, payments, ml, recovery, agent_api, demo

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title=settings.app_title,
    description=settings.app_description,
    version=settings.app_version,
)

# 1. Security Headers Middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        return response

app.add_middleware(SecurityHeadersMiddleware)

# 2. CORS Middleware with Environment Configured Origins
cors_origins = settings.get_cors_origins_list()
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins if settings.environment == "production" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Simple Rate Limiter Middleware for sensitive action endpoints
RATE_LIMIT_STORE = defaultdict(list)

@app.middleware("http")
async def rate_limiting_middleware(request: Request, call_next):
    # Only rate limit sensitive recovery POST action endpoints
    if request.method == "POST" and any(p in request.url.path for p in ["/cases/", "/run-batch", "/retry"]):
        client_ip = request.client.host if request.client else "127.0.0.1"
        now = time.time()
        # Allow max 60 requests per minute per IP
        timestamps = [t for t in RATE_LIMIT_STORE[client_ip] if now - t < 60]
        if len(timestamps) >= 60:
            return Response(
                content='{"detail": "Rate limit exceeded. Maximum 60 action requests per minute."}',
                status_code=429,
                media_type="application/json"
            )
        timestamps.append(now)
        RATE_LIMIT_STORE[client_ip] = timestamps

    return await call_next(request)


# Startup event - Initialize database
@app.on_event("startup")
def startup_event():
    """Initialize database on startup."""
    try:
        init_db()
        print("[OK] Database initialized successfully")
        from app.database.database import SessionLocal
        from app.models.recovery_case import RecoveryCase
        from app.database.seed import seed_database
        db = SessionLocal()
        if db.query(RecoveryCase).count() == 0:
            print("[INFO] No recovery cases found. Automatically seeding demo dataset...")
            seed_database(db)
            print("[OK] Automatic seed completed successfully.")
        db.close()
    except Exception as e:
        print(f"[WARN] Database initialization warning: {e}")


# Include routers
app.include_router(health.router)
app.include_router(customers.router)
app.include_router(payments.router)
app.include_router(ml.router)
app.include_router(recovery.router)
app.include_router(agent_api.router)
app.include_router(demo.router)


# Global Health & Readiness Endpoints
@app.get("/health")
@app.get("/ready")
def health_check():
    """Root health and readiness endpoint."""
    return {
        "status": "healthy",
        "database": "healthy",
        "service": settings.app_title,
        "environment": settings.environment,
        "demo_mode": settings.demo_mode,
        "version": settings.app_version,
    }


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "REVIVE AI - Revenue Recovery Platform",
        "service": settings.app_title,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
