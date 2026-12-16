from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import FRONTEND_DIST
from app.db import Base, engine
from app.routes import documents


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Docs", lifespan=lifespan)
app.include_router(documents.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


dist = Path(FRONTEND_DIST)
if dist.is_dir():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        # Client-side routes all resolve to index.html.
        return FileResponse(dist / "index.html")
