from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.bootstrap import ensure_bootstrap_admin
from app.config import settings
from app.db import SessionLocal, init_db
from app.routers import admin_users, auth, materials


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    with SessionLocal() as session:
        ensure_bootstrap_admin(session)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(admin_users.router)
app.include_router(materials.router)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}