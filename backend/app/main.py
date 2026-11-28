import logging
from contextlib import asynccontextmanager

from alembic import command
from alembic.config import Config
from fastapi import FastAPI, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .api import (
    backups,
    companies,
    databases,
    interviews,
    learning,
    learning_engine,
    practice,
    projects,
    reviews,
    workspace,
)
from .core.config import ROOT

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
log = logging.getLogger("csforge")


def migrate():
    command.upgrade(Config(str(ROOT / "backend/alembic.ini")), "head")


@asynccontextmanager
async def lifespan(_app):
    migrate()
    from .database.session import SessionLocal
    from .modules.learning.seed import seed

    with SessionLocal() as db:
        seed(db)
    log.info("CSForge database ready")
    yield


app = FastAPI(title="CSForge API", version="0.2.0", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])


@app.middleware("http")
async def local_boundary(request: Request, call_next):
    if request.method not in ("GET", "HEAD", "OPTIONS") and request.url.path.startswith("/api/"):
        if request.headers.get("x-csforge-client") != "local-workspace":
            return JSONResponse({"detail": "CSForge client header required"}, status_code=403)
        origin = request.headers.get("origin")
        if origin and origin not in {
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            "http://127.0.0.1:8000",
            "http://localhost:8000",
        }:
            return JSONResponse({"detail": "Untrusted request origin"}, status_code=403)
        try:
            content_length = int(request.headers.get("content-length", "0"))
        except ValueError:
            return JSONResponse({"detail": "Invalid content length"}, status_code=400)
        if content_length < 0 or content_length > 12_000_000:
            return JSONResponse({"detail": "Request too large"}, status_code=413)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.exception_handler(Exception)
async def unexpected(_request, exc):
    log.error("Unhandled application error", exc_info=exc)
    return JSONResponse({"detail": "An unexpected error occurred. Check the local server log."}, status_code=500)


app.include_router(workspace.router)
app.include_router(projects.router)
app.include_router(reviews.router)
app.include_router(learning.router)
app.include_router(learning_engine.router)
app.include_router(databases.router)
app.include_router(practice.router)
app.include_router(companies.router)
app.include_router(interviews.router)
app.include_router(backups.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "version": "0.2.0", "local_only": True}


DIST = ROOT / "frontend/dist"
if (DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/{path:path}", include_in_schema=False)
def frontend(path: str):
    if path.startswith("api/"):
        return JSONResponse({"detail": "API route not found"}, status_code=404)
    if (DIST / "index.html").exists():
        if path == "favicon.svg":
            return FileResponse(DIST / "favicon.svg")
        return FileResponse(DIST / "index.html")
    return JSONResponse(
        {"detail": "Start the Vite frontend on port 5173, or run npm run build in frontend."}, status_code=404
    )
