import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pymongo.errors import PyMongoError
from app.routes import router
from app.version import APP_VERSION
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("workout_app")

app = FastAPI(
    title="90-Day Fat-Loss & Strength Tracker",
    description="Full-stack tracker for the 90-day transformation plan with MongoDB Atlas backend",
    version=APP_VERSION
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    GZipMiddleware,
    minimum_size=1000
)

@app.middleware("http")
async def restore_vercel_path(request: Request, call_next):
    # Restore actual requested path when forwarded via Vercel serverless rewrite (?__path__=...)
    subpath = request.query_params.get("__path__")
    if subpath:
        clean_sub = subpath.lstrip("/")
        request.scope["path"] = f"/api/{clean_sub}"
        # Strip __path__ from query string to preserve original caller query parameters
        qs = request.scope.get("query_string", b"").decode("utf-8")
        clean_qs = "&".join([p for p in qs.split("&") if not p.startswith("__path__=")])
        request.scope["query_string"] = clean_qs.encode("utf-8")
    return await call_next(request)

@app.get("/api")
@app.get("/api/index.py")
def root_api():
    return {"status": "connected", "message": "90-Day Tracker API is online"}

# Register API router across standard and serverless prefixes
app.include_router(router, prefix="/api")
app.include_router(router, prefix="")

@app.exception_handler(404)
async def custom_404_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "detail": f"Route '{request.scope.get('path')}' not found on server",
            "scope_path": request.scope.get("path")
        }
    )

@app.exception_handler(PyMongoError)
async def database_error_handler(request: Request, exc):
    logger.error(f"Database error on {request.scope.get('path')}: {exc}")
    return JSONResponse(
        status_code=503,
        content={"detail": "Service temporarily syncing. Please try again in a few moments."}
    )

# Mount static files
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if not os.path.exists(STATIC_DIR):
    os.makedirs(STATIC_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static_dir")
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static_root")

