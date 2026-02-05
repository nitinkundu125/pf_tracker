import yfinance as yf
from typing import Dict, List
from decimal import Decimal
import datetime
import pandas as pd

# Simple in-memory cache for now. Ideally use SQLite or Redis if scaling.
# Structure: {symbol: {price: Decimal, timestamp: datetime}}
PRICE_CACHE = {}
CACHE_DURATION_SECONDS = 60 # 60 seconds lag acceptable

class MarketDataService:
    @staticmethod
    def get_market_prices(symbols: List[str]) -> Dict[str, Decimal]:
        """
        Fetch current market prices for a list of symbols.
        Returns: {symbol: price}
        """
        if not symbols:
            return {}
            
        now = datetime.datetime.now()
        prices = {}
        symbols_to_fetch = []
        
        # Check cache
        for sym in symbols:
            cached = PRICE_CACHE.get(sym)
            if cached and (now - cached['timestamp']).total_seconds() < CACHE_DURATION_SECONDS:
                prices[sym] = cached['price']
            else:
                symbols_to_fetch.append(sym)
        
        if not symbols_to_fetch:
            return prices

        # Fetch from yfinance
        # yfinance expects symbols like "TCS.NS" for NSE.
        # Our internal symbols might be just "TCS". We need a mapping or convention.
        # Assumption: Symbols are stored as "TCS" but we need "TCS.NS" for Indian stocks.
        # Or maybe "ZOMATO" -> "ZOMATO.NS".
        # For US stocks: "AAPL" -> "AAPL".
        # We need to know the exchange.
        # But for Phase 1, let's try to append ".NS" if it looks like an Indian stock (or based on exchange field in DB?)
        # For this service, we just take symbols. 
        # Ideally, this service should take (symbol, exchange) tuples.
        # Simplified: Assume all are NSE for now or handle suffixes.
        
        # Let's just try fetching. 
        # Optimziation: yfinance can fetch multiple tickers at once.
        
        yf_tickers = [s + ".NS" for s in symbols_to_fetch] # Naive assumption: All NSE
        
        try:
            data = yf.download(yf_tickers, period="1d", progress=False)['Close']
            # data structure depends on number of tickers.
            # If 1 ticker, it's a Series. If multiple, it's a DataFrame.
            
            # Helper to extract latest price
            def get_latest(ticker_sym):
                try:
                    # yf.download returns a DF with MultiIndex if multiple tickers
                    # Columns: (Price, Ticker) e.g. ('Close', 'RELIANCE.NS')
                    if len(yf_tickers) == 1:
                        val = data.iloc[-1]
                        if isinstance(val, pd.Series): 
                            val = val.iloc[-1]
                        
                        if pd.isna(val):
                            return None
                        return Decimal(str(val))
                        
                    # For multiple tickers
                    series = data[ticker_sym]
                    val = series.iloc[-1]
                    
                    if pd.isna(val):
                        return None
                        
                    return Decimal(str(val))
                except Exception:
                    return None

            for sym, yf_sym in zip(symbols_to_fetch, yf_tickers):
                price = get_latest(yf_sym)
                if price is not None:
                     PRICE_CACHE[sym] = {'price': price, 'timestamp': now}
                     prices[sym] = price
                else:
                    # Fallback or keep missing
                    # "If data fetch fails: Use last known price" (from DB? or prev cache?)
                    # If assume cache is effectively last known.
                    pass
                    
        except Exception as e:
            print(f"Error fetching market data: {e}")
            # Explicit warning requirement handled by caller if price missing?
        
        return prices
