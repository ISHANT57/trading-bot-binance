"""
Order Management Module
Handles business logic for order creation and management.
"""

from typing import Dict, Any
from bot.client import BinanceClient, BinanceClientError
from bot.validators import InputValidator, ValidationError
from bot.logging_config import logger


class OrderError(Exception):
    """Custom exception for order-related errors."""
    pass


class OrderManager:
    """
    Manages order creation and processing.
    Coordinates validation, client communication, and response handling.
    """
    
    def __init__(self, client: BinanceClient = None):
        """
        Initialize OrderManager.
        
        Args:
            client: BinanceClient instance. If None, creates a new instance.
        """
        self.client = client or BinanceClient()
        self.validator = InputValidator()
        logger.debug("OrderManager initialized")
    
    def create_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float
    ) -> Dict[str, Any]:
        """
        Create and place a MARKET order.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            
        Returns:
            Order response dictionary
            
        Raises:
            OrderError: If order creation fails
        """
        try:
            logger.info(f"Creating MARKET order: {side} {quantity} {symbol}")
            
            response = self.client.place_order(
                symbol=symbol,
                side=side,
                order_type="MARKET",
                quantity=quantity
            )
            
            logger.info(f"MARKET order created: {response.get('orderId')}")
            return response
            
        except BinanceClientError as e:
            logger.error(f"Market order failed: {str(e)}")
            raise OrderError(f"Market order creation failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in market order: {str(e)}")
            raise OrderError(f"Unexpected error: {str(e)}")
    
    def create_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float
    ) -> Dict[str, Any]:
        """
        Create and place a LIMIT order.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price
            
        Returns:
            Order response dictionary
            
        Raises:
            OrderError: If order creation fails
        """
        try:
            logger.info(f"Creating LIMIT order: {side} {quantity} {symbol} @ {price}")
            
            response = self.client.place_order(
                symbol=symbol,
                side=side,
                order_type="LIMIT",
                quantity=quantity,
                price=price
            )
            
            logger.info(f"LIMIT order created: {response.get('orderId')}")
            return response
            
        except BinanceClientError as e:
            logger.error(f"Limit order failed: {str(e)}")
            raise OrderError(f"Limit order creation failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in limit order: {str(e)}")
            raise OrderError(f"Unexpected error: {str(e)}")
    
    def create_stop_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float
    ) -> Dict[str, Any]:
        """
        Create and place a STOP_MARKET order.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            stop_price: Stop price
            
        Returns:
            Order response dictionary
            
        Raises:
            OrderError: If order creation fails
        """
        try:
            logger.info(f"Creating STOP_MARKET order: {side} {quantity} {symbol} stop @ {stop_price}")
            
            response = self.client.place_order(
                symbol=symbol,
                side=side,
                order_type="STOP_MARKET",
                quantity=quantity,
                stop_price=stop_price
            )
            
            logger.info(f"STOP_MARKET order created: {response.get('orderId')}")
            return response
            
        except BinanceClientError as e:
            logger.error(f"Stop market order failed: {str(e)}")
            raise OrderError(f"Stop market order creation failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in stop market order: {str(e)}")
            raise OrderError(f"Unexpected error: {str(e)}")
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        stop_price: float = None
    ) -> Dict[str, Any]:
        """
        Place an order with automatic type routing.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            order_type: MARKET, LIMIT, or STOP_MARKET
            quantity: Order quantity
            price: Price for LIMIT orders
            stop_price: Stop price for STOP_MARKET orders
            
        Returns:
            Order response dictionary
            
        Raises:
            OrderError: If order placement fails
        """
        if order_type == "MARKET":
            return self.create_market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            if price is None:
                raise OrderError("Price is required for LIMIT orders")
            return self.create_limit_order(symbol, side, quantity, price)
        elif order_type == "STOP_MARKET":
            if stop_price is None:
                raise OrderError("Stop price is required for STOP_MARKET orders")
            return self.create_stop_market_order(symbol, side, quantity, stop_price)
        else:
            raise OrderError(f"Unknown order type: {order_type}")
    
    @staticmethod
    def format_order_response(order_response: Dict[str, Any]) -> str:
        """
        Format order response for display.
        
        Args:
            order_response: Raw order response from API
            
        Returns:
            Formatted string representation
        """
        def safe_get(key: str, default: str = "N/A") -> str:
            value = order_response.get(key)
            if value is None or value == "":
                return default
            return str(value)

        stop_price = safe_get("stopPrice")
        if stop_price == "N/A":
            stop_price = safe_get("triggerPrice")

        timestamp = order_response.get("transactTime")
        if isinstance(timestamp, (int, float)):
            try:
                from datetime import datetime
                timestamp = datetime.utcfromtimestamp(timestamp / 1000.0).strftime("%Y-%m-%d %H:%M:%S UTC")
            except Exception:
                timestamp = str(timestamp)
        else:
            timestamp = safe_get("transactTime")

        output = [
            "\n" + "=" * 60,
            "✓ ORDER PLACED SUCCESSFULLY",
            "=" * 60,
            f"Order ID:       {safe_get('orderId')}",
            f"Symbol:         {safe_get('symbol')}",
            f"Side:           {safe_get('side')}",
            f"Type:           {safe_get('type')}",
            f"Status:         {safe_get('status')}",
            f"Quantity:       {safe_get('origQty')}",
            f"Executed:       {safe_get('executedQty')}",
            f"Avg Price:      {safe_get('avgPrice')}",
            f"Price:          {safe_get('price')}",
            f"Stop Price:     {stop_price}",
            f"Time In Force:  {safe_get('timeInForce')}",
            f"Timestamp:      {timestamp}",
            "=" * 60,
        ]
        return "\n".join(output)
