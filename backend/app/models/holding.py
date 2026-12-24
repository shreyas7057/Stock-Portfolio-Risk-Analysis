from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


class Holding(Base):
    __tablename__ = "holdings"

    __table_args__ = (
        UniqueConstraint(
            "portfolio_id",
            "exchange",
            "symbol",
            name="uq_portfolio_holding"
        ),
        CheckConstraint(
            "quantity > 0",
            name="check_holding_quantity"
        ),
        CheckConstraint(
            "average_price >= 0",
            name="check_average_price"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    portfolio_id: Mapped[int] = mapped_column(
        ForeignKey("portfolios.id", ondelete="CASCADE"),
        nullable=False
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

    instrument_token: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    average_price: Mapped[Decimal] = mapped_column(
        Numeric(18, 4),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    portfolio = relationship(
        "Portfolio",
        back_populates="holdings"
    )