from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core import db
from app.api.routes import users, auth, groups, invites, boards, lists, tasks, members
from app.core.db import init_models

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_models()
    yield

app = FastAPI(title="PrelloAPI", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    users.router,
    prefix="/users",
    tags=["Users Management"]
)

app.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

app.include_router(
    groups.router,
    prefix="/groups",
    tags=["Group Management"]
)

app.include_router(
    invites.router,
    tags = ["Invite Etkileşim"]
)

app.include_router(
    boards.router,
    tags=["Board Management"]
)

app.include_router(
    lists.router,
    tags=["List Management"]
)

app.include_router(
    tasks.router,
    tags=["Task Management"]
)

app.include_router(
    members.router,
    tags=["Member Management"]
)
