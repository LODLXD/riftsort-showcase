"""FastAPI app without starting a server, so tests can call it directly."""

from __future__ import annotations

import asyncio
import contextlib
import logging
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import __version__
from .db import Database

log = logging.getLogger("riftsort")

CHECKPOINT_SECONDS = 300

# User-facing error messages are German, like the rest of the UI
_HTTP_MESSAGES = {
    404: "Nicht gefunden",
    405: "Methode nicht erlaubt",
}

# Strict browser rules: only files from our own server, no embedding in other
# sites. This works because there is no CDN and no tracking.
SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; style-src 'self'; "
        "font-src 'self'; connect-src 'self'; frame-ancestors 'none'; "
        "base-uri 'self'; form-action 'self'"
    ),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
}

# These files must never come from the cache, otherwise the browser shows an
# old UI after an update that points to files which no longer exist.
_NO_CACHE = {"index.html"}


def create_app(db: Database | None = None, static_dir: Path | None = None) -> FastAPI:
    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.db = db or Database()
        task = asyncio.create_task(_checkpoint_loop(app.state.db))
        try:
            yield
        finally:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
            app.state.db.close()

    # No automatic API docs (/docs, /redoc): the Swagger UI loads its files from
    # a CDN, and without a login the API description would be public.
    app = FastAPI(
        title="Riftsort",
        version=__version__,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next):  # type: ignore[no-untyped-def]
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        text = exc.detail if isinstance(exc.detail, str) and exc.detail not in ("Not Found", "Method Not Allowed") else None
        return JSONResponse(
            {"error": text or _HTTP_MESSAGES.get(exc.status_code, "Anfrage fehlgeschlagen")},
            status_code=exc.status_code,
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        fields = [".".join(str(t) for t in e.get("loc", ()) if t != "body") for e in exc.errors()]
        fields = [f for f in fields if f]
        text = "Ungültige Eingabe" + (f": {', '.join(fields)}" if fields else "")
        return JSONResponse({"error": text}, status_code=400)

    @app.exception_handler(Exception)
    async def server_error(_request: Request, exc: Exception) -> JSONResponse:
        # Details go to the log only, never to the browser
        log.exception("Unexpected error", exc_info=exc)
        return JSONResponse({"error": "Interner Serverfehler"}, status_code=500)

    @app.get("/api/health")
    def health() -> dict[str, object]:
        return {"ok": True, "version": __version__}

    # No CORS: frontend and API come from the same server (in production this
    # backend serves the built frontend, in development Vite forwards /api/
    # here). Other sites therefore cannot use the API.
    if static_dir is not None:
        _mount_frontend(app, static_dir)

    return app


def _mount_frontend(app: FastAPI, static_dir: Path) -> None:
    root = static_dir.resolve()
    index = root / "index.html"

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str) -> FileResponse:
        if path.startswith("api/") or path == "api":
            raise StarletteHTTPException(404)
        file = (root / path).resolve()
        # Protection against ../: only files inside the frontend folder
        if path and file.is_relative_to(root) and file.is_file():
            return _file(file)
        if not index.is_file():
            raise StarletteHTTPException(404)
        # Everything else is a page of the UI that React resolves itself
        return _file(index)

    def _file(file: Path) -> FileResponse:
        if file.name in _NO_CACHE:
            cache = "no-cache"
        elif file.parent.name == "assets":
            # Vite adds a hash to the file name, so these may stay cached forever
            cache = "public, max-age=31536000, immutable"
        else:
            cache = "no-cache"
        return FileResponse(file, headers={"Cache-Control": cache})


async def _checkpoint_loop(db: Database) -> None:
    while True:
        await asyncio.sleep(CHECKPOINT_SECONDS)
        try:
            await asyncio.to_thread(db.checkpoint)
        except Exception:  # noqa: BLE001 a failed checkpoint must never stop the server
            log.exception("WAL checkpoint failed")
