from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
import uuid
from app.db.session import get_session
from app.models.portfolio import Portfolio, PortfolioCreate, PortfolioRead

router = APIRouter()

@router.post("/", response_model=PortfolioRead)
def create_portfolio(session: Session = Depends(get_session)):
    """Create a new portfolio with a random UUID."""
    portfolio = Portfolio()
    session.add(portfolio)
    session.commit()
    session.refresh(portfolio)
    return portfolio

@router.get("/{portfolio_id}", response_model=PortfolioRead)
def get_portfolio(portfolio_id: uuid.UUID, session: Session = Depends(get_session)):
    portfolio = session.get(Portfolio, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return portfolio
