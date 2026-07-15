"""
Validator module for validating order parameters.
"""

from bot.exceptions import ValidationError

def validate_symbol(symbol: str) -> str:
    """
    Validates that the symbol is not empty and formatting is correct.
    Returns the cleaned symbol string.
    """
    if not symbol:
        raise ValidationError("Symbol must not be empty.")
    if not isinstance(symbol, str):
        raise ValidationError("Symbol must be a text string.")
    
    cleaned = symbol.strip().upper()
    if not cleaned:
        raise ValidationError("Symbol must not be empty.")
        
    return cleaned

def validate_side(side: str) -> str:
    """
    Validates that the side is either BUY or SELL.
    Returns the cleaned side.
    """
    if not side:
        raise ValidationError("Side must not be empty.")
    if not isinstance(side, str):
        raise ValidationError("Side must be a text string.")
        
    cleaned = side.strip().upper()
    if cleaned not in ("BUY", "SELL"):
        raise ValidationError(f"Invalid side '{side}'. Must be either 'BUY' or 'SELL'.")
        
    return cleaned

def validate_order_type(order_type: str) -> str:
    """
    Validates that the order type is either MARKET or LIMIT.
    Returns the cleaned type.
    """
    if not order_type:
        raise ValidationError("Order type must not be empty.")
    if not isinstance(order_type, str):
        raise ValidationError("Order type must be a text string.")
        
    cleaned = order_type.strip().upper()
    if cleaned not in ("MARKET", "LIMIT"):
        raise ValidationError(f"Invalid order type '{order_type}'. Must be either 'MARKET' or 'LIMIT'.")
        
    return cleaned

def validate_quantity(quantity: float | str | None) -> float:
    """
    Validates that quantity is a positive float.
    Returns the float value.
    """
    if quantity is None:
        raise ValidationError("Quantity is mandatory.")
        
    try:
        val = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Quantity must be a valid number.")
        
    if val <= 0:
        raise ValidationError(f"Invalid quantity {val}. Quantity must be a positive number greater than zero.")
        
    return val

def validate_price(price: float | str | None, order_type: str) -> float | None:
    """
    Validates that price is a positive float if order type is LIMIT.
    Returns the float value, or None if MARKET.
    """
    order_type_clean = validate_order_type(order_type)
    
    if order_type_clean == "LIMIT":
        if price is None:
            raise ValidationError("Price is mandatory for LIMIT orders.")
            
        try:
            val = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid price '{price}'. Price must be a valid number.")
            
        if val <= 0:
            raise ValidationError(f"Invalid price {val}. Price must be a positive number greater than zero.")
            
        return val
    else:
        # For MARKET orders, price is not needed. If provided, we ignore it or return None.
        return None
