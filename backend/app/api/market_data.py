from datetime import datetime
from decimal import Decimal
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.stock_price import StockPrice
from backend.app.schemas.market_data import (
    HistoricalDataRequest
)
from backend.app.services.angel_one_service import (
    AngelOneService
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/market-data",
    tags=["Market Data"]
)


@router.post("/historical")
def fetch_historical_data(
    request: HistoricalDataRequest,
    db: Session = Depends(get_db)
):

    service = AngelOneService()

    try:
        # Authenticate and fetch candles
        candles = service.get_historical_candles(
            exchange=request.exchange,
            instrument_token=request.instrument_token,
            interval=request.interval,
            fromdate=request.fromdate,
            todate=request.todate
        )

        inserted = 0
        updated = 0
        skipped = 0

        for candle in candles:

            if not isinstance(candle, (list, tuple)) or len(candle) != 6:
                skipped += 1
                continue

            candle_time = datetime.fromisoformat(candle[0])

            open_price = Decimal(str(candle[1]))
            high_price = Decimal(str(candle[2]))
            low_price = Decimal(str(candle[3]))
            close_price = Decimal(str(candle[4]))
            volume = int(candle[5])

            existing = db.query(StockPrice).filter(
                StockPrice.symbol == request.symbol,
                StockPrice.exchange == request.exchange,
                StockPrice.timeframe == request.interval,
                StockPrice.candle_time == candle_time
            ).first()

            if existing:

                existing.open = open_price
                existing.high = high_price
                existing.low = low_price
                existing.close = close_price
                existing.volume = volume

                updated += 1

            else:

                stock_price = StockPrice(
                    symbol=request.symbol,
                    exchange=request.exchange,
                    timeframe=request.interval,
                    candle_time=candle_time,
                    open=open_price,
                    high=high_price,
                    low=low_price,
                    close=close_price,
                    volume=volume
                )

                db.add(stock_price)
                inserted += 1

        db.commit()

        return {
            "status": "success",
            "symbol": request.symbol,
            "exchange": request.exchange,
            "interval": request.interval,
            "records_received": len(candles),
            "records_inserted": inserted,
            "records_updated": updated,
            "records_skipped": skipped,
            "records_saved": inserted + updated
        }

    except Exception as exc:

        db.rollback()

        logger.exception(
            "Historical market data ingestion failed."
        )

        print("ERROR TYPE:", type(exc).__name__)
        print("ERROR DETAILS:", str(exc))

        raise HTTPException(
            status_code=502,
            detail=f"Historical data ingestion failed: "
                f"{type(exc).__name__}"
        ) from exc