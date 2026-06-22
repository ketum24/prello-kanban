from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from pathlib import Path
from dotenv import load_dotenv
import os
from app.models import Base

env_path= Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
SQL_DATABASE_URL = os.getenv('DATABASE_URL')

engine = create_async_engine(SQL_DATABASE_URL, connect_args={"check_same_thread": False})
AsyncSessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine)

async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    async with AsyncSessionLocal() as db:
        try:
            yield db
        finally:
            await db.close()