from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from app.core import db
from app.api.routes import users, auth, groups, invites, boards, lists, tasks, members
from app.core.db import init_models

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_models()
    yield

app = FastAPI(title="PrelloAPI", lifespan=lifespan)

default_origins = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174"
allowed_origins = [origin.strip() for origin in os.getenv("CORS_ALLOWED_ORIGINS", default_origins).split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api")


api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users Management"]
)

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

api_router.include_router(
    groups.router,
    prefix="/groups",
    tags=["Group Management"]
)

api_router.include_router(
    invites.router,
    tags = ["Invite Etkileşim"]
)

api_router.include_router(
    boards.router,
    tags=["Board Management"]
)

api_router.include_router(
    lists.router,
    tags=["List Management"]
)

api_router.include_router(
    tasks.router,
    tags=["Task Management"]
)

api_router.include_router(
    members.router,
    tags=["Member Management"]
)

app.include_router(api_router)

