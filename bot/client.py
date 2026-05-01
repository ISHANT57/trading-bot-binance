"""
Binance Futures API Client Module
Handles API communication with Binance Futures Testnet.
"""

import os
import json
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException
from bot.logging_config import logger


# Load environment variables
load_dotenv()


class BinanceClientError(Exception):
    """Custom exception for Binance client errors."""
    pass


class BinanceClient:
    """
    Wrapper for Binance Futures API.
    Uses python-binance library with testnet support.
    """
    
    # Testnet base URL (VERY IMPORTANT - Demo/Testnet URL)
    TESTNET_FUTURES_URL = "https://demo-fapi.binance.com"
    
    def __init__(self):
        """
        Initialize Binance Futures client.
        Loads API credentials from environment variables.
        
        Raises:
            BinanceClientError: If API credentials are missing
        """
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            logger.error("Missing BINANCE_API_KEY or BINANCE_API_SECRET in environment")
            raise BinanceClientError(
                "API credentials not found. Please set BINANCE_API_KEY and BINANCE_API_SECRET in .env file"
            )
        
        try:
            # Initialize client with testnet credentials
            self.client = Client(
                api_key=self.api_key,
                api_secret=self.api_secret,
                testnet=True  # Use testnet mode
            )
            
            # VERY IMPORTANT: Set testnet futures URL
            self.client.FUTURES_URL = self.TESTNET_FUTURES_URL
            
            logger.info("Binance Futures Testnet client initialized successfully")
            logger.info(f"Using Testnet URL: {self.TESTNET_FUTURES_URL}")
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {str(e)}")
            raise BinanceClientError(f"Client initialization failed: {str(e)}")
    
    def get_exchange_info(self) -> Dict[str, Any]:
        """
        Get exchange information and trading rules.
        
        Returns:
            Exchange info dictionary
            
        Raises:
            BinanceClientError: If API call fails
        """
        try:
            logger.debug("Fetching exchange information")
            info = self.client.futures_exchange_info()
            logger.debug(f"Exchange info retrieved")
            return info
        except Exception as e:
            logger.error(f"Failed to get exchange info: {str(e)}")
            raise BinanceClientError(f"Exchange info retrieval failed: {str(e)}")
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information for a specific symbol.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
            
        Returns:
            Symbol info dictionary or None if not found
            
        Raises:
            BinanceClientError: If API call fails
        """
        try:
            logger.debug(f"Fetching symbol info for {symbol}")
            exchange_info = self.get_exchange_info()
            
            for symbol_info in exchange_info.get("symbols", []):
                if symbol_info["symbol"] == symbol:
                    logger.debug(f"Symbol info found for {symbol}")
                    return symbol_info
            
            logger.warning(f"Symbol {symbol} not found in exchange info")
            return None
        except Exception as e:
            logger.error(f"Failed to get symbol info for {symbol}: {str(e)}")
            raise BinanceClientError(f"Symbol info retrieval failed: {str(e)}")
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures Testnet.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
            side: BUY or SELL
            order_type: MARKET, LIMIT, or STOP_MARKET
            quantity: Order quantity
            price: Limit price (required for LIMIT orders)
            stop_price: Stop price (required for STOP_MARKET orders)
            
        Returns:
            Order response dictionary containing:
                - orderId
                - symbol
                - status
                - side
                - type
                - timeInForce
                - origQty
                - executedQty
                - avgPrice
                - transactTime
                
        Raises:
            BinanceClientError: If order placement fails
        """
        try:
            logger.info(
                f"Placing {side} {order_type} order: {quantity} {symbol} "
                f"(price={price}, stop_price={stop_price})"
            )
            
            # Build order parameters
            params = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
            }
            
            # Add price for LIMIT orders
            if order_type == "LIMIT":
                if price is None:
                    raise BinanceClientError("Price required for LIMIT orders")
                params["price"] = price
                params["timeInForce"] = "GTC"  # Good-Till-Cancel
            
            # Add stop price for STOP_MARKET orders
            elif order_type == "STOP_MARKET":
                if stop_price is None:
                    raise BinanceClientError("Stop price required for STOP_MARKET orders")
                params["stopPrice"] = stop_price
            
            # Place the order using futures method
            response = self.client.futures_create_order(**params)
            logger.debug("Full order response: %s", response)
            
            # Log successful order placement
            logger.info(
                f"Order placed successfully: orderId={response.get('orderId')}, "
                f"status={response.get('status')}, "
                f"executedQty={response.get('executedQty')}, "
                f"avgPrice={response.get('avgPrice')}"
            )
            
            return response
            
        except BinanceAPIException as e:
            error_msg = f"Binance API error: {e.status_code} - {e.message}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
        except Exception as e:
            error_msg = f"Order placement failed: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
    
    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get order status by order ID.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
            
        Returns:
            Order details dictionary
            
        Raises:
            BinanceClientError: If order retrieval fails
        """
        try:
            logger.debug(f"Fetching order {order_id} for {symbol}")
            order = self.client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.debug(f"Order retrieved: {order_id}")
            return order
        except Exception as e:
            logger.error(f"Failed to get order {order_id}: {str(e)}")
            raise BinanceClientError(f"Order retrieval failed: {str(e)}")
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an open order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID to cancel
            
        Returns:
            Cancellation response dictionary
            
        Raises:
            BinanceClientError: If cancellation fails
        """
        try:
            logger.info(f"Canceling order {order_id} for {symbol}")
            response = self.client.futures_cancel_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order canceled successfully: orderId={order_id}")
            return response
        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {str(e)}")
            raise BinanceClientError(f"Order cancellation failed: {str(e)}")
