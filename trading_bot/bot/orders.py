"""
Order execution logic for Binance Futures.
"""

import time
from typing import Any, Dict
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

from bot.exceptions import OrderError, ValidationError
from bot.logging_config import logger
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_quantity,
    validate_price
)

def _execute_order(client: Client, order_params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Internal helper to execute the futures order, measure execution time,
    and log all request/response details.
    """
    symbol = order_params.get("symbol")
    order_type = order_params.get("type")
    side = order_params.get("side")
    
    # Log the request
    logger.info(
        "Sending %s %s order for %s. Parameters: %s",
        side, order_type, symbol, order_params
    )
    
    start_time = time.perf_counter()
    try:
        # Call the python-binance futures endpoint
        # Endpoint: POST /fapi/v1/order
        response = client.futures_create_order(**order_params)
        execution_time = time.perf_counter() - start_time
        
        # Log response and execution time
        logger.info(
            "Order executed successfully in %.4f seconds. Response: %s",
            execution_time, response
        )
        return response
        
    except (BinanceAPIException, BinanceOrderException) as e:
        execution_time = time.perf_counter() - start_time
        logger.error(
            "Binance exception during order placement (%.4f seconds): code=%s, msg=%s",
            execution_time, e.code, e.message
        )
        logger.debug("Stack trace:", exc_info=True)
        
        # Format a friendly error message for the user based on code/message
        friendly_msg = f"Binance error ({e.code}): {e.message}"
        raise OrderError(friendly_msg) from e
        
    except Exception as e:
        execution_time = time.perf_counter() - start_time
        logger.exception(
            "Unexpected error during order placement (%.4f seconds): %s",
            execution_time, str(e)
        )
        raise OrderError(f"Unexpected error placing order: {str(e)}") from e

def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float
) -> Dict[str, Any]:
    """
    Places a MARKET order on Binance USDT-M Futures Testnet.
    
    Parameters:
        client: The initialized Binance Client.
        symbol: The trading pair (e.g. BTCUSDT).
        side: BUY or SELL.
        quantity: Quantity of the symbol to buy/sell.
    """
    # Validate parameters
    symbol_clean = validate_symbol(symbol)
    side_clean = validate_side(side)
    quantity_clean = validate_quantity(quantity)
    
    order_params = {
        "symbol": symbol_clean,
        "side": side_clean,
        "type": "MARKET",
        "quantity": quantity_clean
    }
    
    return _execute_order(client, order_params)

def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float
) -> Dict[str, Any]:
    """
    Places a LIMIT order on Binance USDT-M Futures Testnet.
    
    Parameters:
        client: The initialized Binance Client.
        symbol: The trading pair (e.g. BTCUSDT).
        side: BUY or SELL.
        quantity: Quantity of the symbol to buy/sell.
        price: Price at which to execute the limit order.
    """
    # Validate parameters
    symbol_clean = validate_symbol(symbol)
    side_clean = validate_side(side)
    quantity_clean = validate_quantity(quantity)
    price_clean = validate_price(price, "LIMIT")
    
    order_params = {
        "symbol": symbol_clean,
        "side": side_clean,
        "type": "LIMIT",
        "quantity": quantity_clean,
        "price": price_clean,
        "timeInForce": "GTC" # Good 'Til Cancelled (mandatory for LIMIT orders)
    }
    
    return _execute_order(client, order_params)
