from typing import List, BinaryIO
from app.models.transaction import TransactionCreate
from app.core.exceptions import BrokerNotSupportedError
from .base import BaseImporter
from .zerodha import ZerodhaImporter
from .groww import GrowwImporter

class ImportService:
    IMPORTERS: List[BaseImporter] = [
        ZerodhaImporter,
        GrowwImporter
    ]

    @classmethod
    def detect_broker(cls, file_content: bytes, filename: str) -> BaseImporter:
        errors = []
        for importer in cls.IMPORTERS:
            # Try fast identify first
            if importer.identify(file_content, filename):
                return importer
            
            # If failed, get reason
            _, reason = importer.check_compatibility(file_content, filename)
            errors.append(f"{importer.__name__}: {reason}")
            
        error_msg = " | ".join(errors)
        raise BrokerNotSupportedError(f"Detection Failed: {error_msg}")

    @classmethod
    def import_transactions(cls, file: BinaryIO, filename: str, portfolio_id: str) -> List[TransactionCreate]:
        content = file.read()
        importer_cls = cls.detect_broker(content, filename)
        
        # Instantiate importer (if needed, currently they are static-ish)
        importer = importer_cls() 
        
        # Reset file pointer for parsing?
        # The importers use BytesIO on content or rely on file.
        # Importers implemented so far use 'file' as BinaryIO but assume it might be read.
        # But 'identify' read specific chunks. 
        # Easier to pass a new BytesIO of the content to the parser to avoid seek issues.
        import io
        file_obj = io.BytesIO(content)
        file_obj.name = filename # Preserve name for checking extension
        
        return importer.parse(file_obj, portfolio_id)
