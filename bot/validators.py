"""
Input Validation Module
Validates all user inputs for the trading bot.
"""

import re
from typing import Tuple
from bot.logging_config import logger


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class InputValidator:
    """Validates trading order inputs."""
    
    # Valid order sides
    VALID_SIDES = {"BUY", "SELL"}
    
    # Valid order types
    VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}
    
    # Minimum and maximum quantity constraints
    MIN_QUANTITY = 0.0001
    MAX_QUANTITY = 1000000
    
    # Minimum and maximum price constraints
    MIN_PRICE = 0.0001
    MAX_PRICE = 1000000
    
    @staticmethod
    def validate_symbol(symbol: str) -> str:
        """
        Validate trading symbol format.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            
        Returns:
            Validated symbol in uppercase
            
        Raises:
            ValidationError: If symbol is invalid
        """
        if not symbol or not isinstance(symbol, str):
            raise ValidationError("Symbol must be a non-empty string")
        
        symbol = symbol.upper().strip()
        
        # Basic symbol validation: 6-8 characters, alphanumeric
        if not re.match(r"^[A-Z0-9]{6,8}$", symbol):
            raise ValidationError(
                f"Invalid symbol '{symbol}'. Must be 6-8 alphanumeric characters (e.g., BTCUSDT)"
            )
        
        logger.debug(f"Symbol validation passed: {symbol}")
        return symbol
    
    @staticmethod
    def validate_side(side: str) -> str:
        """
        Validate order side (BUY/SELL).
        
        Args:
            side: Order side
            
        Returns:
            Validated side in uppercase
            
        Raises:
            ValidationError: If side is invalid
        """
        if not side or not isinstance(side, str):
            raise ValidationError("Side must be a non-empty string")
        
        side = side.upper().strip()
        
        if side not in InputValidator.VALID_SIDES:
            raise ValidationError(
                f"Invalid side '{side}'. Must be one of: {', '.join(InputValidator.VALID_SIDES)}"
            )
        
        logger.debug(f"Side validation passed: {side}")
        return side
    
    @staticmethod
    def validate_order_type(order_type: str) -> str:
        """
        Validate order type (MARKET/LIMIT/STOP_MARKET).
        
        Args:
            order_type: Type of order
            
        Returns:
            Validated order type in uppercase
            
        Raises:
            ValidationError: If order type is invalid
        """
        if not order_type or not isinstance(order_type, str):
            raise ValidationError("Order type must be a non-empty string")
        
        order_type = order_type.upper().strip()
        
        if order_type not in InputValidator.VALID_ORDER_TYPES:
            raise ValidationError(
                f"Invalid order type '{order_type}'. Must be one of: {', '.join(InputValidator.VALID_ORDER_TYPES)}"
            )
        
        logger.debug(f"Order type validation passed: {order_type}")
        return order_type
    
    @staticmethod
    def validate_quantity(quantity: str) -> float:
        """
        Validate order quantity.
        
        Args:
            quantity: Order quantity as string
            
        Returns:
            Validated quantity as float
            
        Raises:
            ValidationError: If quantity is invalid
        """
        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            raise ValidationError(f"Quantity must be a valid number, got '{quantity}'")
        
        if qty <= 0:
            raise ValidationError(f"Quantity must be greater than 0, got {qty}")
        
        if qty < InputValidator.MIN_QUANTITY:
            raise ValidationError(
                f"Quantity must be at least {InputValidator.MIN_QUANTITY}, got {qty}"
            )
        
        if qty > InputValidator.MAX_QUANTITY:
            raise ValidationError(
                f"Quantity must not exceed {InputValidator.MAX_QUANTITY}, got {qty}"
            )
        
        logger.debug(f"Quantity validation passed: {qty}")
        return qty
    
    @staticmethod
    def validate_price(price: str) -> float:
        """
        Validate order price.
        
        Args:
            price: Order price as string
            
        Returns:
            Validated price as float
            
        Raises:
            ValidationError: If price is invalid
        """
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be a valid number, got '{price}'")
        
        if p <= 0:
            raise ValidationError(f"Price must be greater than 0, got {p}")
        
        if p < InputValidator.MIN_PRICE:
            raise ValidationError(
                f"Price must be at least {InputValidator.MIN_PRICE}, got {p}"
            )
        
        if p > InputValidator.MAX_PRICE:
            raise ValidationError(
                f"Price must not exceed {InputValidator.MAX_PRICE}, got {p}"
            )
        
        logger.debug(f"Price validation passed: {p}")
        return p
    
    @staticmethod
    def validate_stop_price(stop_price: str) -> float:
        """
        Validate stop price for STOP_MARKET orders.
        
        Args:
            stop_price: Stop price as string
            
        Returns:
            Validated stop price as float
            
        Raises:
            ValidationError: If stop price is invalid
        """
        try:
            sp = float(stop_price)
        except (ValueError, TypeError):
            raise ValidationError(f"Stop price must be a valid number, got '{stop_price}'")
        
        if sp <= 0:
            raise ValidationError(f"Stop price must be greater than 0, got {sp}")
        
        if sp < InputValidator.MIN_PRICE:
            raise ValidationError(
                f"Stop price must be at least {InputValidator.MIN_PRICE}, got {sp}"
            )
        
        if sp > InputValidator.MAX_PRICE:
            raise ValidationError(
                f"Stop price must not exceed {InputValidator.MAX_PRICE}, got {sp}"
            )
        
        logger.debug(f"Stop price validation passed: {sp}")
        return sp
    
    @staticmethod
    def validate_order_params(
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str = None,
        stop_price: str = None
    ) -> Tuple[str, str, str, float, float, float]:
        """
        Validate all order parameters together and handle type-specific validation.
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT/STOP_MARKET)
            quantity: Order quantity
            price: Order price (required for LIMIT)
            stop_price: Stop price (required for STOP_MARKET)
            
        Returns:
            Tuple of validated (symbol, side, order_type, quantity, price, stop_price)
            
        Raises:
            ValidationError: If any parameter is invalid
        """
        # Validate basic parameters
        symbol = InputValidator.validate_symbol(symbol)
        side = InputValidator.validate_side(side)
        order_type = InputValidator.validate_order_type(order_type)
        quantity = InputValidator.validate_quantity(quantity)
        
        # Type-specific validations
        if order_type == "LIMIT":
            if price is None:
                raise ValidationError("Price is required for LIMIT orders")
            price = InputValidator.validate_price(price)
            stop_price = None
        elif order_type == "STOP_MARKET":
            if stop_price is None:
                raise ValidationError("Stop price is required for STOP_MARKET orders")
            stop_price = InputValidator.validate_stop_price(stop_price)
            price = None
        else:  # MARKET
            price = None
            stop_price = None
        
        logger.info(
            f"Order validation successful: {side} {order_type} {quantity} {symbol} "
            f"(price={price}, stop_price={stop_price})"
        )
        
        return symbol, side, order_type, quantity, price, stop_price
