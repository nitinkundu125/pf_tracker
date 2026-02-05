class PortfolioException(Exception):
    """Base exception for the application."""
    pass

class DataValidationError(PortfolioException):
    """Raised when data validation fails."""
    pass

class ImporterError(PortfolioException):
    """Raised when import fails."""
    pass

class BrokerNotSupportedError(ImporterError):
    """Raised when broker cannot be detected."""
    pass

class DuplicateTransactionError(DataValidationError):
    """Raised when a duplicate transaction is detected."""
    pass
