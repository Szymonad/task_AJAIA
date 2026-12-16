from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import FRONTEND_DIST
from sqlalchemy.orm import Session

from app.db import Base, engine
from app.routes import auth, documents, shares, uploads
from app.seed import seed_users


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        seed_users(db)
    yield


app = FastAPI(title="Docs", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(shares.router)
app.include_router(uploads.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


dist = Path(FRONTEND_DIST)
if dist.is_dir():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "Not found")
        file = (dist / path).resolve()
        if path and file.is_file() and file.is_relative_to(dist.resolve()):
            return FileResponse(file)
        # Client-side routes all resolve to index.html.
        return FileResponse(dist / "index.html")
