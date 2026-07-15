"""
Utility functions for the Binance Futures Trading Bot.
"""

from datetime import datetime
import time

def mask_api_key(api_key: str | None) -> str:
    """
    Mask an API key for safe logging.
    Example: hbWx********************6PF4
    """
    if not api_key:
        return "None"
    
    # If the key is too short, just return a default masked representation
    if len(api_key) <= 8:
        return "****"
        
    start = api_key[:4]
    end = api_key[-4:]
    mask_len = max(4, len(api_key) - 8)
    return f"{start}{'*' * mask_len}{end}"

def format_timestamp(epoch_ms: int | None) -> str:
    """
    Convert an epoch timestamp in milliseconds to a human-readable local time string.
    """
    if epoch_ms is None:
        return "N/A"
    try:
        dt = datetime.fromtimestamp(epoch_ms / 1000.0)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(epoch_ms)

def format_price(price: float | str | None) -> str:
    """
    Format price for printing.
    """
    if price is None:
        return "N/A"
    try:
        val = float(price)
        return f"{val:.4f}"
    except (ValueError, TypeError):
        return str(price)

def format_quantity(qty: float | str | None) -> str:
    """
    Format quantity for printing.
    """
    if qty is None:
        return "N/A"
    try:
        val = float(qty)
        return f"{val:.6f}".rstrip("0").rstrip(".")
    except (ValueError, TypeError):
        return str(qty)
