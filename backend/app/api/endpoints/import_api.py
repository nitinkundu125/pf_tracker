from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form
from sqlmodel import Session
import uuid
from typing import List

from app.db.session import get_session
from app.services.importer.service import ImportService
from app.services.validation import ValidationService
from app.models.transaction import TransactionCreate, Transaction
from app.core.exceptions import PortfolioException

router = APIRouter()

@router.post("/upload")
def import_transactions(
    portfolio_id: uuid.UUID = Form(...),
    file: UploadFile = File(...),
    session: Session = Depends(get_session)
):
    try:
        # 1. Parse transactions
        # Note: Validations inside parser are strict per requirement
        transactions_create = ImportService.import_transactions(
             file.file, file.filename, str(portfolio_id)
        )
        
        # 2. Validate and Check Duplicates (Strict)
        ValidationService.validate_and_check_duplicates(session, transactions_create)
        
        # 3. Save to DB
        db_transactions = [Transaction.from_orm(t) for t in transactions_create]
        session.add_all(db_transactions)
        session.commit()
        
        return {"status": "success", "count": len(db_transactions)}
        
    except (PortfolioException, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Log unexpected errors
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
