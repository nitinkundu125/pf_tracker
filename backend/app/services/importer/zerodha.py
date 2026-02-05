import pandas as pd
from typing import List, BinaryIO
from datetime import datetime
from decimal import Decimal
import io
import uuid

from .base import BaseImporter
from app.models.transaction import TransactionCreate, AssetType, TransactionType

class ZerodhaImporter(BaseImporter):
    @classmethod
    def identify(cls, file_content: bytes, filename: str) -> bool:
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(file_content), header=None, nrows=20)
            elif filename.endswith('.xlsx'):
                df = pd.read_excel(io.BytesIO(file_content), header=None, nrows=20)
            else:
                return False
            
            idx = cls.find_header_row(df)
            return idx != -1
        except Exception as e:
            print(f"[Zerodha Importer] Identity Error: {e}")
            return False

    @classmethod
    def find_header_row(cls, df: pd.DataFrame) -> int:
        """
        Scans top rows to find the one with required columns.
        Returns index of the header row, or -1 if not found.
        """
        # We need to flexibly check usage.
        # Required concepts: Symbol, Quantity, Price, Date, Type, Exchange(maybe?)
        
        for idx in range(min(20, len(df))):
            row_vals = set(str(v).lower().strip() for v in df.iloc[idx].values)
            
            # Check for standard tradebook headers
            # User example: Symbol, ISIN, Trade Date, Exchange, Segment, Series, Trade Type, Auction, Quantity, Price...
            has_symbol = 'symbol' in row_vals
            has_qty = 'quantity' in row_vals or 'qty' in row_vals
            has_price = 'price' in row_vals
            has_date = 'trade date' in row_vals or 'trade_date' in row_vals or 'order date' in row_vals
            has_type = 'type' in row_vals or 'trade type' in row_vals or 'bk_buy_sell' in row_vals
            
            # Strict enough?
            if has_symbol and has_qty and has_price and has_date and has_type:
                return idx+1
        
        return -1

    @classmethod
    def check_compatibility(cls, file_content: bytes, filename: str) -> (bool, str):
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(file_content), header=None, nrows=20)
            elif filename.endswith('.xlsx'):
                df = pd.read_excel(io.BytesIO(file_content), header=None, nrows=20)
            else:
                return False, "File extension must be .csv or .xlsx"
            
            # Use logic to find header
            idx = cls.find_header_row(df)
            if idx == -1:
                 return False, f"Could not find Zerodha headers (Need Symbol, Quantity, Price, Trade Date, Trade Type). Scanned first 20 rows."
            
            return True, ""
        except Exception as e:
            return False, f"Error reading file: {str(e)}"

    def parse(self, file: BinaryIO, portfolio_id: str) -> List[TransactionCreate]:
        try:
            # Need to find header row again to parse correctly
            file.seek(0)
            ext = '.xlsx' if (hasattr(file, 'name') and file.name.endswith('.xlsx')) else '.csv'
            
            # Read first 20 rows no header
            if ext == '.xlsx':
                preview_df = pd.read_excel(file, header=None, nrows=20)
            else:
                preview_df = pd.read_csv(file, header=None, nrows=20)
                
            header_row_idx = self.find_header_row(preview_df)
            if header_row_idx == -1:
                 raise ValueError("Could not find header row.")
            
            # Now read full file with correct header. 
            # Note: find_header_row returns "1-based" or logic?
            # if find_header_row returns idx+1 where idx is row index.
            # pd.read_excel(header=idx) uses that row.
            # So if finding at idx=0, we returned 1. Header is 0.
            actual_header_index = header_row_idx - 1 
            
            file.seek(0)
            if ext == '.xlsx':
                df = pd.read_excel(file, header=actual_header_index)
            else:
                df = pd.read_csv(file, header=actual_header_index)
                
        except Exception as e:
            raise ValueError(f"Failed to read file: {str(e)}")

        transactions = []
        
        # Normalize headers
        df.columns = [c.lower().strip() for c in df.columns]
        
        for index, row in df.iterrows():
            try:
                # Flexible Mapping
                symbol = row.get('symbol')
                exchange = row.get('exchange', 'NSE') # Default acceptable?
                
                # Date
                trade_date_str = row.get('trade_date') or row.get('trade date') or row.get('order date')
                if not trade_date_str:
                     raise ValueError("Missing trade date")

                # Parse Date (Zerodha often uses YYYY-MM-DD or DD-MM-YYYY)
                try:
                    trade_date = pd.to_datetime(trade_date_str).date()
                except:
                    raise ValueError(f"Invalid date format in row {index}: {trade_date_str}")

                # Type
                raw_type = row.get('type') or row.get('trade type') or row.get('bk_buy_sell')
                if not raw_type:
                     raise ValueError("Missing transaction type")
                
                trans_type = TransactionType.BUY if str(raw_type).upper().strip() in ['BUY', 'B'] else TransactionType.SELL
                
                # Asset Type Inference (Simple for now)
                segment = str(row.get('segment', '')).upper()
                if 'EQ' in segment:
                    asset_type = AssetType.EQUITY
                elif 'MF' in segment:
                    asset_type = AssetType.MF
                else:
                    asset_type = AssetType.EQUITY # Default fallback
                
                # Qty
                qty_val = row.get('quantity') or row.get('qty')
                qty = Decimal(str(qty_val))
                
                # Price
                price_val = row.get('price') or row.get('rate')
                price = Decimal(str(price_val))
                
                if qty <= 0:
                    raise ValueError(f"Negative quantity in row {index}")
                
                txn = TransactionCreate(
                    portfolio_id=uuid.UUID(portfolio_id),
                    symbol=symbol,
                    exchange=exchange,
                    asset_type=asset_type,
                    transaction_type=trans_type,
                    quantity=qty,
                    price=price,
                    currency="INR", # Zerodha is INR
                    trade_date=trade_date,
                    broker="ZERODHA",
                    raw_file_reference="imported_file" 
                )
                transactions.append(txn)
            except Exception as e:
                # STRICT VALIDATION: Fail parsing if any row is bad?
                raise ValueError(f"Error parsing row {index}: {str(e)}")

        return transactions
