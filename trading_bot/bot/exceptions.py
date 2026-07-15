"""
Custom exception hierarchy for the trading bot.

All user-facing errors derive from TradingBotError so the CLI layer
can catch a single base class and render a friendly message.
"""


class TradingBotError(Exception):
    """Base exception for all trading-bot errors."""


class ConfigurationError(TradingBotError):
    """Raised when required configuration is missing or invalid."""


class ValidationError(TradingBotError):
    """Raised when user-supplied order parameters fail validation."""


class ConnectionError(TradingBotError):
    """Raised when the bot cannot reach the Binance API."""


class OrderError(TradingBotError):
    """Raised when order placement fails on the exchange side."""
