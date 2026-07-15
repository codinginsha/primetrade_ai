"""
Binance client initialization and connection verification.
"""

import logging
import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException

from bot.config import Config
from bot.exceptions import ConnectionError, TradingBotError
from bot.logging_config import logger

def get_binance_client() -> Client:
    """
    Creates and returns a python-binance Client configured for Futures Testnet.
    Credentials must be validated before calling this.
    """
    Config.validate()
    
    # Initialize the client. python-binance handles testnet through the testnet=True flag.
    # It points base URLs to testnet.binance.vision (spot) and testnet.binancefuture.com (futures).
    try:
        client = Client(
            api_key=Config.API_KEY,
            api_secret=Config.API_SECRET,
            testnet=True
        )
        return client
    except Exception as e:
        logger.exception("Failed to initialize Binance Client object.")
        raise ConnectionError(f"Failed to initialize Binance Client: {str(e)}")

def verify_connection(client: Client) -> bool:
    """
    Verifies network connectivity and API credentials by checking the futures account.
    Returns True if connection and credentials are valid.
    Raises ConnectionError if authentication or network fails.
    """
    masked_key = Config.get_masked_api_key()
    logger.info("Verifying connection to Binance Futures Testnet using API Key: %s", masked_key)
    
    try:
        # First, check network connectivity using a public ping endpoint
        logger.debug("Pinging Binance Futures Testnet...")
        client.futures_ping()
        
        # Second, check credentials using an authenticated endpoint
        logger.debug("Retrieving account information to verify credentials...")
        client.futures_account()
        
        logger.info("Connection and credentials verified successfully.")
        return True
        
    except BinanceAPIException as e:
        # Standard errors from Binance API
        logger.error("Binance API Exception during connection verification: code=%s, msg=%s", e.code, e.message)
        logger.debug("Stack trace:", exc_info=True)
        
        # Code -2008 or -1002 generally means invalid API key or signature.
        # Code -2015 is also common for testnet keys that are missing Futures permissions or were created on the wrong site.
        if e.code in (-2008, -1002, -1022, -2015) or "API-key" in e.message or "Signature" in e.message or "Invalid API-key" in e.message:
            raise ConnectionError(
                "Authentication failed. Binance rejected the supplied API key/secret. "
                "Please ensure you are using Binance Futures Testnet credentials created on "
                "the Binance Futures Testnet site, that the key has Futures permissions enabled, "
                "and that any IP restrictions allow this machine. Recreate the keys and update your .env file."
            ) from e
        else:
            raise ConnectionError(
                f"Binance API returned error {e.code} during verification: {e.message}"
            ) from e
            
    except (requests.exceptions.ConnectTimeout, requests.exceptions.Timeout) as e:
        logger.error("Network timeout during connection verification: %s", str(e))
        logger.debug("Stack trace:", exc_info=True)
        raise ConnectionError(
            "Connection timeout. The request to Binance Futures Testnet timed out. "
            "Please check your internet connection and try again."
        ) from e
        
    except (requests.exceptions.ConnectionError, requests.exceptions.RequestException) as e:
        logger.error("Network connection failure during connection verification: %s", str(e))
        logger.debug("Stack trace:", exc_info=True)
        raise ConnectionError(
            "Network connection failure. Unable to reach Binance Futures Testnet. "
            "Verify your internet connection and DNS settings."
        ) from e
        
    except Exception as e:
        logger.exception("Unexpected error during connection verification.")
        raise ConnectionError(f"Unexpected connection verification failure: {str(e)}") from e
