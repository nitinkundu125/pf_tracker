import sys
import uuid
from sqlmodel import Session, create_engine, select
from app.models.transaction import Transaction
from app.services.analytics import AnalyticsService
from app.services.market_data import MarketDataService

# Setup DB connection
sqlite_file_name = "/Users/nitinkundu/pf_tracker/backend/portfolio.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
engine = create_engine(sqlite_url)

def debug_analytics(portfolio_id_str):
    try:
        pid = uuid.UUID(portfolio_id_str)
        print(f"Debugging Portfolio: {pid}")
        
        with Session(engine) as session:
            # 1. Check Transactions
            txns = session.exec(select(Transaction).where(Transaction.portfolio_id == pid)).all()
            print(f"Found {len(txns)} transactions.")
            if not txns:
                print("No transactions found!")
                return

            symbols = list(set(t.symbol for t in txns))
            print(f"Symbols: {symbols}")
            
            # 2. Mock Market Data (to isolate logic vs yfinance)
            # Or try real fetch? Let's try real fetch first.
            print("Fetching market data...")
            prices = MarketDataService.get_market_prices(symbols)
            print(f"Prices: {prices}")
            
            # 3. Run Analytics
            print("Running Analytics...")
            summary = AnalyticsService.get_portfolio_summary(session, pid, prices)
            print("Success!")
            print(summary)
            
    except Exception as e:
        print("CRASHED:")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # User provided ID: 829a8cd5-b46b-4c0d-839d-690eb9c7c5b1
    debug_analytics("829a8cd5-b46b-4c0d-839d-690eb9c7c5b1")
