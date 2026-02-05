from abc import ABC, abstractmethod
from typing import List, BinaryIO
from app.models.transaction import TransactionCreate

class BaseImporter(ABC):
    @classmethod
    @abstractmethod
    def identify(cls, file_content: bytes, filename: str) -> bool:
        """Return True if this importer can handle the file."""
        pass

    @classmethod
    def check_compatibility(cls, file_content: bytes, filename: str) -> (bool, str):
        """Return (True, "") if compatible, else (False, reason)."""
        return (False, "Not implemented")

    @abstractmethod
    def parse(self, file: BinaryIO, portfolio_id: str) -> List[TransactionCreate]:
        """Parse the file and return a list of TransactionCreate objects."""
        pass
