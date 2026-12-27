from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from backend.app.core.database import (
    Base,
    engine,
    test_connection,
)

# Import models to register their metadata
from backend.app import models
from backend.app.api.portfolio import router as portfolio_router
from backend.app.api.broker import router as broker_router

from backend.app.api.market_data import (
    router as market_data_router
)

from backend.app.api.risk import router as risk_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Portfolio Risk Agent",
    description="AI-powered portfolio risk monitoring system",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "AI Portfolio Risk Agent API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/db-check")
def database_check():
    try:
        test_connection()

        return {
            "status": "success",
            "database": "connected"
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed."
        ) from exc


app.include_router(portfolio_router)
app.include_router(broker_router)
app.include_router(market_data_router)
app.include_router(risk_router)