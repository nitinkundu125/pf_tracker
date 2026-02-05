from decimal import Decimal
from datetime import date
from enum import Enum
import uuid
from typing import Optional
from sqlmodel import SQLModel, Field

class AssetType(str, Enum):
    EQUITY = "EQUITY"
    MF = "MF"
    ETF = "ETF"
    GOLD = "GOLD"
    US_EQUITY = "US_EQUITY"

class TransactionType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class TransactionBase(SQLModel):
    symbol: str = Field(index=True)
    exchange: str
    asset_type: AssetType
    transaction_type: TransactionType
    quantity: Decimal = Field(gt=0, decimal_places=4) # Require positive quantity
    price: Decimal = Field(ge=0, decimal_places=4)
    currency: str = Field(default="INR")
    trade_date: date
    broker: str
    raw_file_reference: Optional[str] = None

class Transaction(TransactionBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    portfolio_id: uuid.UUID = Field(foreign_key="portfolio.id", index=True)

class TransactionCreate(TransactionBase):
    portfolio_id: uuid.UUID

class TransactionRead(TransactionBase):
    id: int
    portfolio_id: uuid.UUID
