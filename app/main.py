from fastapi import FastAPI
from contexlib import asynccontextmanager
from core import db
from api.routes import users


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_models()
    yield

app = FastAPI(title="PrelloAPI", lifespan=lifespan)

app.include_router(
    users.router,
    prefix="/users",
    tags=["Users Management"]
)





