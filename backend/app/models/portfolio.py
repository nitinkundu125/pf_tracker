from typing import Optional
from datetime import datetime
import uuid
from sqlmodel import SQLModel, Field

class PortfolioBase(SQLModel):
    pass

class Portfolio(PortfolioBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PortfolioCreate(PortfolioBase):
    pass

class PortfolioRead(PortfolioBase):
    id: uuid.UUID
    created_at: datetime
