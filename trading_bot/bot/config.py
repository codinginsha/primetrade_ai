"""
Configuration management for the trading bot.
Loads API credentials from environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from bot.exceptions import ConfigurationError
from bot.utils import mask_api_key

# Load the project .env file explicitly so it works regardless of the current working directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)

class Config:
    """Holds configuration parameters for the application."""

    API_KEY = os.getenv("API_KEY")
    API_SECRET = os.getenv("API_SECRET")

    # Placeholders to detect unconfigured setups
    PLACEHOLDERS = {
        "your_api_key_here",
        "your_api_secret_here",
        "<YOUR_API_KEY>",
        "<YOUR_API_SECRET>",
        ""
    }

    @staticmethod
    def _normalize_value(value: str | None) -> str:
        """Trim whitespace and strip wrapping quotes from config values."""
        if value is None:
            return ""

        normalized = str(value).strip()
        if len(normalized) >= 2 and normalized[0] == normalized[-1] and normalized[0] in {'"', "'"}:
            normalized = normalized[1:-1].strip()

        return normalized

    @classmethod
    def _refresh(cls):
        """Reload credentials from the environment and normalize them for use."""
        dotenv_path = Path.cwd() / ".env"
        if not dotenv_path.exists():
            dotenv_path = PROJECT_ROOT / ".env"

        load_dotenv(dotenv_path=dotenv_path, override=True)

        cls.API_KEY = cls._normalize_value(os.getenv("API_KEY"))
        cls.API_SECRET = cls._normalize_value(os.getenv("API_SECRET"))

        # Keep the environment variables in sync so later calls use the normalized values.
        os.environ["API_KEY"] = cls.API_KEY
        os.environ["API_SECRET"] = cls.API_SECRET

    @classmethod
    def validate(cls):
        """
        Validates that API credentials are set and are not placeholder values.
        Raises ConfigurationError if invalid.
        """
        cls._refresh()

        if not cls.API_KEY or not cls.API_SECRET:
            raise ConfigurationError(
                "API credentials not found. Please create a .env file and add "
                "your Binance Futures Testnet API_KEY and API_SECRET."
            )

        if cls.API_KEY in cls.PLACEHOLDERS or cls.API_SECRET in cls.PLACEHOLDERS:
            raise ConfigurationError(
                "API credentials not configured. Please edit the .env file and replace "
                "placeholder values with your actual Binance Futures Testnet API_KEY and API_SECRET."
            )

    @classmethod
    def get_masked_api_key(cls) -> str:
        """Returns the masked representation of the API key."""
        cls._refresh()
        return mask_api_key(cls.API_KEY)
