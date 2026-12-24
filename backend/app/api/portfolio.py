from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.portfolio import Portfolio
from backend.app.models.holding import Holding

from backend.app.schemas.portfolio import (
    PortfolioCreate,
    PortfolioResponse,
)

from backend.app.schemas.holding import (
    HoldingCreate,
    HoldingResponse,
)


router = APIRouter(
    prefix="/api/v1/portfolios",
    tags=["Portfolios"]
)


# 1. Create a portfolio
@router.post(
    "",
    response_model=PortfolioResponse,
    status_code=status.HTTP_201_CREATED
)
def create_portfolio(
    portfolio_data: PortfolioCreate,
    db: Session = Depends(get_db)
):
    portfolio = Portfolio(
        name=portfolio_data.name.strip(),
        broker=portfolio_data.broker
    )

    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)

    return portfolio


# 2. Retrieve all portfolios
@router.get("", response_model=list[PortfolioResponse])
def get_portfolios(db: Session = Depends(get_db)):

    portfolios = (
        db.query(Portfolio)
        .order_by(Portfolio.id)
        .all()
    )

    return portfolios


# 3. Retrieve a specific portfolio
@router.get("/{portfolio_id}", response_model=PortfolioResponse)
def get_portfolio(
    portfolio_id: int,
    db: Session = Depends(get_db)
):

    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id
    ).first()

    if not portfolio:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found"
        )

    return portfolio


# 4. Add stock holding to a portfolio
@router.post(
    "/{portfolio_id}/holdings",
    response_model=HoldingResponse,
    status_code=status.HTTP_201_CREATED
)
def add_holding(
    portfolio_id: int,
    holding_data: HoldingCreate,
    db: Session = Depends(get_db)
):

    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id
    ).first()

    if not portfolio:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found"
        )

    holding = Holding(
        portfolio_id=portfolio_id,
        symbol=holding_data.symbol,
        exchange=holding_data.exchange,
        instrument_token=holding_data.instrument_token,
        quantity=holding_data.quantity,
        average_price=holding_data.average_price
    )

    try:
        db.add(holding)
        db.commit()
        db.refresh(holding)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="This stock already exists in the portfolio."
        )

    return holding


# 5. Retrieve all holdings of a portfolio
@router.get(
    "/{portfolio_id}/holdings",
    response_model=list[HoldingResponse]
)
def get_holdings(
    portfolio_id: int,
    db: Session = Depends(get_db)
):

    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id
    ).first()

    if not portfolio:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found"
        )

    holdings = db.query(Holding).filter(
        Holding.portfolio_id == portfolio_id
    ).order_by(Holding.id).all()

    return holdings