from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PortfolioCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    broker: str | None = Field(default=None, max_length=50)


class PortfolioResponse(BaseModel):
    id: int
    name: str
    broker: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)