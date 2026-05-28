from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

from contextlib import asynccontextmanager
from app.core.database import engine, Base, AsyncSessionLocal
from sqlalchemy import select
import app.models # Ensure all models are imported
import uuid

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://192.168.0.103:3000",
        "null"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

from app.modules.data_sources.router import router as data_sources_router
app.include_router(data_sources_router, prefix=f"{settings.API_V1_STR}/data-sources", tags=["data-sources"])

from app.modules.queries.router import router as queries_router
app.include_router(queries_router, prefix=f"{settings.API_V1_STR}/queries", tags=["queries"])

from app.modules.datasets.router import router as datasets_router
app.include_router(datasets_router, prefix=f"{settings.API_V1_STR}/datasets", tags=["datasets"])

from app.modules.charts.router import router as charts_router
app.include_router(charts_router, prefix=f"{settings.API_V1_STR}/charts", tags=["charts"])

from app.modules.dashboards.router import router as dashboards_router
app.include_router(dashboards_router, prefix=f"{settings.API_V1_STR}/dashboards", tags=["dashboards"])
