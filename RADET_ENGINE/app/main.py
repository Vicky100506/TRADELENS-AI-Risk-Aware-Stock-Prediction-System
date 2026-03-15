from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers.predict import router as predict_router


# ======================================================
# FastAPI Application
# ======================================================

app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,

    # Disable documentation for production
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)


# ======================================================
# Enable CORS (Frontend access)
# ======================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],     # allow frontend apps
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ======================================================
# Startup Event
# ======================================================

@app.on_event("startup")
async def startup_event():

    print("\n===================================")
    print("🚀 RADET AI Backend Started")
    print(f"Version: {settings.API_VERSION}")
    print("===================================\n")


# ======================================================
# Health Check Endpoint
# ======================================================

@app.get("/")
def health_check():

    return {
        "service": "RADET AI",
        "status": "running",
        "version": settings.API_VERSION
    }


# ======================================================
# Register API Routes
# ======================================================

app.include_router(predict_router)