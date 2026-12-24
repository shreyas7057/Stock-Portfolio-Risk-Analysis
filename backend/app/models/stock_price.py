from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    DateTime,
    Index,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class StockPrice(Base):
    __tablename__ = "stock_prices"

    __table_args__ = (
        UniqueConstraint(
            "symbol",
            "exchange",
            "timeframe",
            "candle_time",
            name="uq_stock_price_candle"
        ),
        Index(
            "idx_stock_price_lookup",
            "symbol",
            "exchange",
            "candle_time"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    symbol: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    exchange: Mapped[str] = mapped_column(
        String(20),
        default="NSE",
        nullable=False
    )

    timeframe: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    candle_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    open: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    high: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    low: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    close: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    volume: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False
    )