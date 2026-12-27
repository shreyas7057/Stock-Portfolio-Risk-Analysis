from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.stock_price import StockPrice
from backend.app.services.risk_engine import (
    calculate_daily_returns
)

from backend.app.services.risk_engine import (
    calculate_daily_returns,
    calculate_volatility_and_drawdown,
    calculate_sharpe_and_var
)

from fastapi import APIRouter, Depends, HTTPException, Query


router = APIRouter(
    prefix="/api/v1/risk",
    tags=["Risk Analysis"]
)


@router.get("/stock/{symbol}/returns")
def get_stock_returns(
    symbol: str,
    exchange: str = "NSE",
    db: Session = Depends(get_db)
):

    symbol = symbol.strip().upper()
    exchange = exchange.strip().upper()

    price_records = (
        db.query(StockPrice)
        .filter(
            StockPrice.symbol == symbol,
            StockPrice.exchange == exchange,
            StockPrice.timeframe == "ONE_DAY"
        )
        .order_by(StockPrice.candle_time.asc())
        .all()
    )

    if not price_records:
        raise HTTPException(
            status_code=404,
            detail="No historical price data found for this stock."
        )

    try:
        returns = calculate_daily_returns(price_records)

        return {
            "symbol": symbol,
            "exchange": exchange,
            "records_used": len(price_records),
            "returns_calculated": len(price_records) - 1,
            "total_return_pct": returns[-1]["cumulative_return_pct"],
            "data": returns
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc


@router.get("/stock/{symbol}/metrics")
def get_stock_risk_metrics(
    symbol: str,
    exchange: str = "NSE",
    db: Session = Depends(get_db)
):

    symbol = symbol.strip().upper()
    exchange = exchange.strip().upper()

    price_records = (
        db.query(StockPrice)
        .filter(
            StockPrice.symbol == symbol,
            StockPrice.exchange == exchange,
            StockPrice.timeframe == "ONE_DAY"
        )
        .order_by(StockPrice.candle_time.asc())
        .all()
    )

    if not price_records:
        raise HTTPException(
            status_code=404,
            detail="No historical price data found."
        )

    try:

        metrics = calculate_volatility_and_drawdown(
            price_records
        )

        return {
            "symbol": symbol,
            "exchange": exchange,
            "records_used": len(price_records),
            "daily_returns_used": len(price_records) - 1,
            "metrics": metrics
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc


@router.get("/stock/{symbol}/advanced-metrics")
def get_advanced_risk_metrics(
    symbol: str,
    exchange: str = "NSE",

    risk_free_rate_pct: float = Query(
        default=0.0,
        ge=0,
        le=30
    ),

    confidence_level: float = Query(
        default=0.95,
        ge=0.90,
        le=0.99
    ),

    db: Session = Depends(get_db)
):

    symbol = symbol.strip().upper()
    exchange = exchange.strip().upper()

    price_records = (
        db.query(StockPrice)
        .filter(
            StockPrice.symbol == symbol,
            StockPrice.exchange == exchange,
            StockPrice.timeframe == "ONE_DAY"
        )
        .order_by(StockPrice.candle_time.asc())
        .all()
    )

    if not price_records:
        raise HTTPException(
            status_code=404,
            detail="No historical price data found."
        )

    try:

        metrics = calculate_sharpe_and_var(
            price_records=price_records,
            annual_risk_free_rate=risk_free_rate_pct / 100,
            confidence_level=confidence_level
        )

        return {
            "symbol": symbol,
            "exchange": exchange,
            "records_used": len(price_records),
            "metrics": metrics,
            "data_quality_warning": (
                "Limited historical observations. "
                "Risk estimates may be unstable."
                if len(price_records) < 60
                else None
            )
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

@router.get("/stock/{symbol}/advanced-metrics")
def get_advanced_risk_metrics(
    symbol: str,
    exchange: str = "NSE",

    risk_free_rate_pct: float = Query(
        default=0.0,
        ge=0,
        le=30
    ),

    confidence_level: float = Query(
        default=0.95,
        ge=0.90,
        le=0.99
    ),

    db: Session = Depends(get_db)
):

    symbol = symbol.strip().upper()
    exchange = exchange.strip().upper()

    price_records = (
        db.query(StockPrice)
        .filter(
            StockPrice.symbol == symbol,
            StockPrice.exchange == exchange,
            StockPrice.timeframe == "ONE_DAY"
        )
        .order_by(StockPrice.candle_time.asc())
        .all()
    )

    if not price_records:
        raise HTTPException(
            status_code=404,
            detail="No historical price data found."
        )

    try:

        metrics = calculate_sharpe_and_var(
            price_records=price_records,
            annual_risk_free_rate=risk_free_rate_pct / 100,
            confidence_level=confidence_level
        )

        return {
            "symbol": symbol,
            "exchange": exchange,
            "records_used": len(price_records),
            "metrics": metrics,
            "data_quality_warning": (
                "Limited historical observations. "
                "Risk estimates may be unstable."
                if len(price_records) < 60
                else None
            )
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc