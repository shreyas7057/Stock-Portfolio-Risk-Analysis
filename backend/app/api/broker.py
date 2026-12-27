from fastapi import APIRouter, HTTPException

from backend.app.services.angel_one_service import (
    AngelOneService
)
from typing import Literal

from fastapi import APIRouter, HTTPException, Query


router = APIRouter(
    prefix="/api/v1/broker",
    tags=["Broker Integration"]
)


@router.post("/angel-one/connect")
def connect_angel_one():

    try:
        service = AngelOneService()

        result = service.connect()

        return result

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc


@router.get("/angel-one/search-scrip")
def search_angel_scrip(
    exchange: Literal["NSE", "BSE"] = "NSE",
    query: str = Query(..., min_length=1, max_length=50)
):

    try:
        service = AngelOneService()

        results = service.search_scrip(
            exchange,
            query.strip()
        )

        return {
            "status": "success",
            "exchange": exchange,
            "query": query,
            "results": [
                {
                    "exchange": item.get("exchange"),
                    "trading_symbol": item.get("tradingsymbol"),
                    "instrument_token": item.get("symboltoken")
                }
                for item in results
            ]
        }

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Angel One instrument search failed."
        ) from exc