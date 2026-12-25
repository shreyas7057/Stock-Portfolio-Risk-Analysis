from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


MAX_DAYS = {
    "ONE_MINUTE": 30,
    "THREE_MINUTE": 60,
    "FIVE_MINUTE": 100,
    "TEN_MINUTE": 100,
    "FIFTEEN_MINUTE": 200,
    "THIRTY_MINUTE": 200,
    "ONE_HOUR": 400,
    "ONE_DAY": 2000,
}


class HistoricalDataRequest(BaseModel):

    symbol: str = Field(min_length=1, max_length=50)

    exchange: Literal["NSE", "BSE"] = "NSE"

    instrument_token: str = Field(min_length=1, max_length=50)

    interval: Literal[
        "ONE_MINUTE",
        "THREE_MINUTE",
        "FIVE_MINUTE",
        "TEN_MINUTE",
        "FIFTEEN_MINUTE",
        "THIRTY_MINUTE",
        "ONE_HOUR",
        "ONE_DAY",
    ] = "ONE_DAY"

    fromdate: datetime
    todate: datetime

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, value):
        return value.strip().upper()

    @model_validator(mode="after")
    def validate_dates(self):

        if self.fromdate.tzinfo is None or self.todate.tzinfo is None:
            raise ValueError(
                "Dates must include a timezone, e.g. +05:30"
            )

        if self.todate <= self.fromdate:
            raise ValueError(
                "todate must be later than fromdate"
            )

        max_days = MAX_DAYS[self.interval]

        if (self.todate - self.fromdate).total_seconds() > max_days * 86400:
            raise ValueError(
                f"{self.interval} supports a maximum range of {max_days} days."
            )

        return self