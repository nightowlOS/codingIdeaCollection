import logging
import logging.config
import uuid
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request, Response
from structlog.contextvars import bind_contextvars, clear_contextvars

from .core.config import settings
from .api.v1.api import api_router
from . import webhooks

# Configure logging
# This will be expanded later
logging.basicConfig(level=logging.INFO)
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
        structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S", utc=False),
        structlog.dev.ConsoleRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)
log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic here
    log.info("Application startup...")
    yield
    # Shutdown logic here
    log.info("Application shutdown.")


app = FastAPI(
    title="AI Insights API",
    version="0.1.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def request_context_middleware(request: Request, call_next):
    # Clear context vars at the start of a new request
    clear_contextvars()

    # Generate a unique request ID
    request_id = str(uuid.uuid4())
    bind_contextvars(request_id=request_id)

    log.info("Request started", method=request.method, url=str(request.url))

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id

    log.info(
        "Request finished",
        status_code=response.status_code,
    )
    return response


@app.get("/")
async def read_root():
    """Welcome endpoint."""
    return {"message": "Welcome to AI Insights API"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


# Include routers
app.include_router(api_router, prefix=settings.API_V1_STR)
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
