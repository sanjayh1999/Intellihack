"""
FastAPI main application.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.database import init_db
from app.routers import transactions, budgets, goals, chat, insights
from app.routers import settings as settings_router
from app.routers import reports as reports_router

app_settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("🚀 Starting Personal Financial AI Assistant...")
    init_db()
    print("✅ Database initialized")
    yield
    # Shutdown
    print("👋 Shutting down...")


app = FastAPI(
    title=app_settings.app_name,
    description="""
    A multi-agent AI system for personal finance management.
    
    ## Features
    
    * **Transaction Tracking** - Add and categorize transactions with AI-powered classification
    * **Budget Management** - Set and track budgets by category
    * **Goal Tracking** - Set financial goals and monitor progress
    * **AI Insights** - Get personalized financial insights and recommendations
    * **Chat Interface** - Ask questions about your finances in natural language
    
    ## Privacy
    
    All data is stored locally. Transaction data never leaves your device.
    LLM queries are anonymized and contain no PII.
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(transactions.router, prefix="/api/v1")
app.include_router(budgets.router, prefix="/api/v1")
app.include_router(goals.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(insights.router, prefix="/api/v1")
app.include_router(settings_router.router, prefix="/api/v1")
app.include_router(reports_router.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": app_settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
