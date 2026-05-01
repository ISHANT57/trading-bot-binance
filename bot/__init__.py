"""
Binance Futures Trading Bot - Core Package
"""

__version__ = "1.0.0"
__author__ = "Trading Engineering Team"

from bot.client import BinanceClient
from bot.orders import OrderManager
from bot.validators import InputValidator

__all__ = ["BinanceClient", "OrderManager", "InputValidator"]
