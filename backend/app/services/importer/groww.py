import pandas as pd
from typing import List, BinaryIO
from decimal import Decimal
import io
import uuid
import uuid as uuid_pkg

from .base import BaseImporter
from app.models.transaction import TransactionCreate, AssetType, TransactionType

class GrowwImporter(BaseImporter):
    @classmethod
    def identify(cls, file_content: bytes, filename: str) -> bool:
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(file_content), nrows=5)
            elif filename.endswith('.xlsx'):
                df = pd.read_excel(io.BytesIO(file_content), nrows=5)
            else:
                return False
            
            # Groww typically has 'isin', 'symbol', 'quantity', 'cost price', 'market price'
            headers = set(col.lower().strip() for col in df.columns)
            # Groww might have different formats for stocks vs MF. This is a best guess for now.
            # Common columns: 'company name', 'isin', 'quantity', 'avg. price'
            is_match = {'quantity', 'isin'}.issubset(headers) or {'quantity', 'symbol'}.issubset(headers)
            if not is_match:
                 print(f"[Groww Importer] Identity Failed. Found: {headers}. Expected (subsets): {{'quantity', 'isin'}} OR {{'quantity', 'symbol'}}")
            return is_match
        except Exception as e:
            print(f"[Groww Importer] Identity Error: {e}")
            return False

    @classmethod
    def check_compatibility(cls, file_content: bytes, filename: str) -> (bool, str):
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(file_content), nrows=5)
            elif filename.endswith('.xlsx'):
                df = pd.read_excel(io.BytesIO(file_content), nrows=5)
            else:
                return False, "File extension must be .csv or .xlsx"
            
            headers = set(col.lower().strip() for col in df.columns)
            # Logic from identify
            is_match = {'quantity', 'isin'}.issubset(headers) or {'quantity', 'symbol'}.issubset(headers)
            if not is_match:
                return False, f"Missing columns for Groww (Need 'quantity' AND ('isin' or 'symbol')). Found: {headers}"
            return True, ""
        except Exception as e:
            return False, f"Error reading file: {str(e)}"

    def parse(self, file: BinaryIO, portfolio_id: str) -> List[TransactionCreate]:
        try:
            file.seek(0)
            if hasattr(file, 'name') and file.name.endswith('.xlsx'):
                df = pd.read_excel(file)
            else:
                df = pd.read_csv(file)
        except Exception as e:
            raise ValueError(f"Failed to read file: {str(e)}")

        transactions = []
        df.columns = [c.lower().strip() for c in df.columns]

        for index, row in df.iterrows():
            try:
                # Groww column mapping (Approximation, needs real sample verification)
                symbol = row.get('symbol') or row.get('company name')
                isin = row.get('isin', '')
                
                # Groww often allows exporting "Holdings" which is just a snapshot.
                # However, for a *tracker*, we ideally want "Transactions" (Order History).
                # If the user provides a "Transactions" report, columns are different.
                # 'stock name', 'exchange', 'trade date', 'type', 'quantity', 'price'
                
                if 'trade date' in df.columns: # It is a transaction report
                    trade_date_str = row['trade date']
                    trade_date = pd.to_datetime(trade_date_str).date()
                    
                    txn_type = TransactionType.BUY if str(row['type']).lower() == 'buy' else TransactionType.SELL
                    qty = Decimal(str(row['quantity']))
                    price = Decimal(str(row['avg. price'] if 'avg. price' in row else row['price']))
                    exchange = row.get('exchange', 'NSE') # Default to NSE if missing
                    
                else: # It might be a holdings report - which is problematic for calculating P&L accurately if we want history.
                    # But the requirement says "Upload broker reports once" and "Computes portfolio analytics".
                    # Usually this implies transaction history.
                    # If it's just holdings, we can treat them as "Initial BUYs" at avg price.
                    # Let's assume Transaction Report is preferred, but fallback to Holdings if needed?
                    # "Duplicate trade -> FAIL" implies we want individual trades.
                    # I'll stick to Transaction Report structure for now.
                     raise ValueError("Groww report must be an Order/Transaction History report, not just Holdings.")

                if qty <= 0:
                    raise ValueError(f"Negative quantity in row {index}")

                txn = TransactionCreate(
                    portfolio_id=uuid.UUID(portfolio_id),
                    symbol=symbol,
                    exchange=exchange,
                    asset_type=AssetType.EQUITY, # Groww CSVs usually separate Stocks/MF. Need detection.
                    transaction_type=txn_type,
                    quantity=qty,
                    price=price,
                    currency="INR",
                    trade_date=trade_date,
                    broker="GROWW",
                    raw_file_reference="imported_file"
                )
                transactions.append(txn)
            except Exception as e:
                raise ValueError(f"Error parsing row {index}: {str(e)}")
        
        return transactions
