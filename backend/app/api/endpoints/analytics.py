from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
import uuid
from typing import Dict, Any

from app.db.session import get_session
from app.services.analytics import AnalyticsService
from app.services.market_data import MarketDataService

router = APIRouter()

@router.get("/{portfolio_id}/summary")
def get_analytics(portfolio_id: uuid.UUID, session: Session = Depends(get_session)):
    try:
        # 1. Get unique symbols
        from app.models.transaction import Transaction
        from sqlmodel import select
        
        txns = session.exec(select(Transaction).where(Transaction.portfolio_id == portfolio_id)).all()
        symbols = list(set(t.symbol for t in txns))
        
        # 2. Fetch Market Data
        # Ensure symbols are clean strings
        clean_symbols = [str(s) for s in symbols if s]
        prices = MarketDataService.get_market_prices(clean_symbols)
        
        # 3. Compute Analytics
        summary = AnalyticsService.get_portfolio_summary(session, portfolio_id, prices)
        
        return summary
    except Exception as e:
        import traceback
        traceback.print_exc() # Print to backend console
        raise HTTPException(status_code=500, detail=f"Analytics failed: {str(e)}")
