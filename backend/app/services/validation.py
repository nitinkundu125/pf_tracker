from datetime import date
from decimal import Decimal
from sqlmodel import Session, select
from typing import List

from app.models.transaction import TransactionCreate, Transaction
from app.core.exceptions import DataValidationError, DuplicateTransactionError

class ValidationService:
    @staticmethod
    def validate_transaction_logic(txn: TransactionCreate):
        """Pure logic validation without DB dependency."""
        if txn.quantity <= 0:
            raise DataValidationError(f"Quantity must be positive: {txn.quantity}")
        if txn.price < 0:
            raise DataValidationError(f"Price must be non-negative: {txn.price}")
        if txn.trade_date > date.today():
            raise DataValidationError(f"Trade date cannot be in the future: {txn.trade_date}")

    @staticmethod
    def validate_duplicates(session: Session, txn: TransactionCreate):
        """Check for duplicates in DB."""
        # Strict duplicate check: Same portfolio, symbol, date, type, quantity, price
        # This prevents re-importing the same trade execution.
        query = select(Transaction).where(
            Transaction.portfolio_id == txn.portfolio_id,
            Transaction.symbol == txn.symbol,
            Transaction.trade_date == txn.trade_date,
            Transaction.transaction_type == txn.transaction_type,
            Transaction.quantity == txn.quantity,
            Transaction.price == txn.price
        )
        existing = session.exec(query).first()
        if existing:
            raise DuplicateTransactionError(
                f"Duplicate transaction found for {txn.symbol} on {txn.trade_date}"
            )

    @classmethod
    def validate_and_check_duplicates(cls, session: Session, transactions: List[TransactionCreate]):
        for txn in transactions:
            cls.validate_transaction_logic(txn)
            cls.validate_duplicates(session, txn)
