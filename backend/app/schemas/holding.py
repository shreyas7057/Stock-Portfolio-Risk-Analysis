from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class HoldingCreate(BaseModel):
    symbol: str = Field(min_length=1, max_length=50)
    exchange: str = Field(default="NSE", max_length=20)
    instrument_token: str | None = Field(default=None, max_length=50)

    quantity: Decimal = Field(gt=0)
    average_price: Decimal = Field(ge=0)

    @field_validator("symbol", "exchange")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return value.strip().upper()


class HoldingResponse(BaseModel):
    id: int
    portfolio_id: int
    symbol: str
    exchange: str
    instrument_token: str | None
    quantity: Decimal
    average_price: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)