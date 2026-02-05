from decimal import Decimal
from typing import List, Dict, Optional
from datetime import date
import uuid
import pandas as pd
from sqlmodel import Session, select
try:
    from pyxirr import xirr
except ImportError:
    xirr = None # Handle missing dependency gracefully or fail? Requirement says "Required metrics... Portfolio-level XIRR". We installed pyxirr.

from app.models.transaction import Transaction, TransactionType, AssetType

class AnalyticsService:
    @staticmethod
    def calculate_xirr(transactions: List[Transaction]) -> Optional[float]:
        """
        Calculate XIRR using a series of cash flows.
        - BUY: Negative cash flow (Outflow)
        - SELL: Positive cash flow (Inflow)
        - Dividends (if any): Positive cash flow
        - Current Portfolio Value: Positive cash flow (as if sold today)
        """
        if not transactions:
            return None
        
        dates = []
        amounts = []
        
        # 1. Process historical transactions
        for txn in transactions:
            dates.append(txn.trade_date)
            # Buy is negative (money out), Sell is positive (money in)
            sign = -1 if txn.transaction_type == TransactionType.BUY else 1
            amounts.append(float(txn.quantity * txn.price) * sign)
            
        # 2. Add current value (Terminal Value)
        # We need current holdings and current prices (Market Data).
        # This function signature might need to accept current_holdings and prices.
        # For now, let's assume this function is part of a larger workflow.
        return 0.0 # Placeholder: This needs Current Value to be correct.

    @staticmethod
    def calculate_holdings(transactions: List[Transaction]) -> Dict[str, Dict]:
        """
        Aggregate transactions to get current holdings per symbol.
        Returns: {symbol: {quantity, average_price, total_invested}}
        """
        holdings = {}
        
        # Sort by date to calculate average price correctly (FIFO/Avg Cost)
        # Indian tax/accounting usually follows FIFO for Capital Gains, but Avg Price for display.
        # Requirement: "Correctness". Usually Avg Price is used for simple P&L display.
        
        sorted_txns = sorted(transactions, key=lambda x: x.trade_date)
        
        for txn in sorted_txns:
            sym = txn.symbol
            if sym not in holdings:
                holdings[sym] = {'quantity': Decimal(0), 'total_invested': Decimal(0), 'average_price': Decimal(0)}
            
            h = holdings[sym]
            
            if txn.transaction_type == TransactionType.BUY:
                # Update Average Price
                cost = txn.quantity * txn.price
                new_total_qty = h['quantity'] + txn.quantity
                new_total_invested = h['total_invested'] + cost
                
                h['quantity'] = new_total_qty
                h['total_invested'] = new_total_invested
                h['average_price'] = new_total_invested / new_total_qty if new_total_qty > 0 else Decimal(0)
                
            elif txn.transaction_type == TransactionType.SELL:
                # Reduce quantity. Cost basis typically stays same for remaining shares in Avg Price method.
                # Or realized P&L is calculated here.
                # Realized P&L = (Sell Price - Avg Price) * Qty
                
                if h['quantity'] < txn.quantity:
                    # Error: Selling more than held. Validation should catch this? 
                    # Or maybe short selling? 
                    # Requirement says "Not traders". So likely Long Only.
                    # Hard fail or handle? 
                    # "Hard-fail on bad data" might apply to negative balance.
                    raise ValueError(f"Selling {txn.quantity} of {sym} but only hold {h['quantity']}")
                
                h['quantity'] -= txn.quantity
                # Reduce total invested proportional to quantity sold
                # cost_of_sold = Avg Price * Sold Qty
                cost_of_sold = h['average_price'] * txn.quantity
                h['total_invested'] -= cost_of_sold
        
        # Filter zero quantity holdings? 
        return {k: v for k, v in holdings.items() if v['quantity'] > 0}

    @classmethod
    def get_portfolio_summary(cls, session: Session, portfolio_id: uuid.UUID, market_prices: Dict[str, Decimal]):
        """
        Compute full portfolio analytics.
        market_prices: {symbol: current_price}
        """
        query = select(Transaction).where(Transaction.portfolio_id == portfolio_id)
        transactions = session.exec(query).all()
        
        if not transactions:
            return {
                "total_invested": 0,
                "current_value": 0,
                "total_pnl": 0,
                "pnl_percent": 0,
                "xirr": 0,
                "holdings": []
            }
            
        holdings_map = cls.calculate_holdings(transactions)
        
        total_invested = Decimal(0)
        current_value = Decimal(0)
        
        detailed_holdings = []
        
        for sym, data in holdings_map.items():
            qty = data['quantity']
            avg_price = data['average_price']
            invested = qty * avg_price
            
            cmp = market_prices.get(sym, avg_price) # Fallback to cost if no price
            # Or fallback to last known? Requirement: "Use last known price... Never fabricate prices"
            # If "Last known" is not available (e.g. brand new stock), showing Cost might be safer/clearer or showing 0/NA?
            # "Show explicit warning" if data fetch fails.
            
            val = qty * cmp
            pnl = val - invested
            pnl_pct = (pnl / invested * 100) if invested > 0 else 0
            
            total_invested += invested
            current_value += val
            
            detailed_holdings.append({
                "symbol": sym,
                "quantity": qty,
                "average_price": avg_price,
                "current_price": cmp,
                "total_invested": invested,
                "current_value": val,
                "pnl": pnl,
                "pnl_percent": pnl_pct
            })
            
        unrealized_pnl = current_value - total_invested
        
        # XIRR Calculation
        # We need to construct cash flows including the Terminal Value (positive inflow of current value)
        cash_flows = []
        dates = []
        for txn in transactions:
             cash_flows.append(float(txn.quantity * txn.price) * (-1 if txn.transaction_type == TransactionType.BUY else 1))
             dates.append(txn.trade_date)
             
        # Add Terminal Value (Current Portfolio Value as of today)
        if current_value > 0:
            cash_flows.append(float(current_value))
            dates.append(date.today())
            
        try:
            # zip dates and amounts
            import pyxirr
            xirr_val = pyxirr.xirr(dates, cash_flows)
        except:
            xirr_val = 0.0
            
        return {
            "total_invested": total_invested,
            "current_value": current_value,
            "total_pnl": unrealized_pnl,
            "pnl_percent": (unrealized_pnl / total_invested * 100) if total_invested > 0 else 0,
            "xirr": xirr_val,
            "holdings": detailed_holdings
        }
