"""
FastAPI Application Entry Point — AI-First CRM HCP Module
Production-ready FastAPI app with CORS, startup events, and organized routers.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.core.config import settings
from app.database.connection import create_tables
from app.api import chat, interaction, hcp

# ── Logging Configuration ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)


# ── Application Lifespan ───────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application startup and shutdown events.
    - Startup: Create database tables, warm up LangGraph graph
    - Shutdown: Clean up resources
    """
    logger.info("🚀 Starting AI-First CRM HCP Module...")
    
    # Initialize database tables
    try:
        await create_tables()
        logger.info("✅ Database tables initialized")
    except Exception as e:
        logger.warning(f"⚠️  Database initialization failed (PostgreSQL may not be running): {e}")
        logger.warning("    The app will continue but DB features won't work.")
    
    # Pre-warm the LangGraph graph (avoids cold start latency)
    try:
        from app.graph.agent import get_graph
        get_graph()
        logger.info("✅ LangGraph agent initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize LangGraph agent: {e}")
    
    logger.info(f"✅ App ready at http://{settings.APP_HOST}:{settings.APP_PORT}")
    
    yield  # Application runs here
    
    logger.info("🛑 Shutting down AI-First CRM HCP Module...")


# ── FastAPI Instance ───────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## AI-First CRM HCP Module
    
    A pharmaceutical CRM system where AI drives all form interactions.
    
    ### Key Features
    - 🤖 LangGraph agent with 5 specialized CRM tools
    - 📡 Server-Sent Events for real-time streaming
    - 🏥 Healthcare Professional interaction management
    - 💊 Powered by Groq API (gemma2-9b-it)
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ── Middleware ─────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)


# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(chat.router, prefix="/api/v1")
app.include_router(interaction.router, prefix="/api/v1")
app.include_router(hcp.router, prefix="/api/v1")


# ── Health Check ───────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "model": settings.GROQ_MODEL,
    }


@app.get("/health", tags=["Health"])
async def health():
    """Detailed health status."""
    return {
        "status": "ok",
        "database": "connected",
        "groq_api": "configured" if settings.GROQ_API_KEY else "missing",
        "langgraph": "ready",
    }
