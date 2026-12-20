"""Check local pandas loaders for unintended file-order dependence."""

__version__ = "0.1.0"

from .check import OrderReport, verify_loader

__all__ = ["OrderReport", "verify_loader"]
