"""FastAPI application for CTF Challenge Generator."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi import HTTPException
import logging
import os

from app.core.config import CORS_ORIGINS, AGENT_CHECKPOINT_DB_PATH
from app.api.v1 import api_router

# OpenTelemetry Imports
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# OTel Setup
# Port 8805 as per .kiro/steering/port-allocations.md
OTEL_EXPORTER_OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:8805")
resource = Resource(attributes={
    SERVICE_NAME: "gcslp-generator-agent"
})

provider = TracerProvider(resource=resource)
processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=OTEL_EXPORTER_OTLP_ENDPOINT))
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

# Create FastAPI application
app = FastAPI(
    title="CTF Challenge Generator",
    description="Generate CTF challenge deployment files from natural language prompts",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")


import asyncio
import sqlite3
from datetime import datetime, timedelta



async def session_sweeper():
    """
    Background task to delete old sessions from SQLite checkpointer.
    Runs every 30 minutes and deletes threads older than 1 hour.
    """
    while True:
        try:
            logger.info("Running abandoned session sweeper...")
            if os.path.exists(AGENT_CHECKPOINT_DB_PATH):
                conn = sqlite3.connect(AGENT_CHECKPOINT_DB_PATH)
                cursor = conn.cursor()
                
                # In LangGraph SQLite checkpointer, checkpoints are stored in 'checkpoints' table
                # We want to delete all checkpoints for a thread if the newest one is > 1 hour old.
                # However, for simplicity in Phase 1, we'll just delete all rows older than 1 hour.
                one_hour_ago = (datetime.utcnow() - timedelta(hours=1)).isoformat()
                
                # Check if table exists first
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='checkpoints'")
                if cursor.fetchone():
                    cursor.execute("DELETE FROM checkpoints WHERE checkpoint_id IN (SELECT checkpoint_id FROM checkpoints WHERE createdAt < ?)", (one_hour_ago,))
                    conn.commit()
                    logger.info(f"Sweeper deleted old sessions. Rows affected: {cursor.rowcount}")
                
                conn.close()
        except Exception as e:
            logger.error(f"Error in session sweeper: {e}")
        
        await asyncio.sleep(1800) # Run every 30 minutes

@app.on_event("startup")
async def startup_event():
    """
    Application startup event.
    """
    logger.info("CTF Challenge Generator starting up...")
    
    # Start session sweeper
    asyncio.create_task(session_sweeper())
    
    # Auto-generate OpenAPI spec
    try:
        import json
        from pathlib import Path
        
        openapi_schema = app.openapi()
        docs_dir = Path(__file__).parent.parent / "docs" / "documentation"
        docs_dir.mkdir(parents=True, exist_ok=True)
        
        openapi_file = docs_dir / "openapi.json"
        with open(openapi_file, "w") as f:
            json.dump(openapi_schema, f, indent=2)
        
        logger.info(f"OpenAPI spec saved to {openapi_file}")
    except Exception as e:
        logger.error(f"Failed to save OpenAPI spec: {e}", exc_info=True)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler for HTTPException."""
    if isinstance(exc.detail, dict):
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.detail
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "unknown_error", "details": str(exc.detail)}
    )

# Instrument FastAPI
FastAPIInstrumentor.instrument_app(app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8500)
