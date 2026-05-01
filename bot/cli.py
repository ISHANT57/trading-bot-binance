"""
Command-Line Interface Module
Provides CLI entry point for the trading bot.
"""

import sys
import argparse
from bot.client import BinanceClient, BinanceClientError
from bot.orders import OrderManager, OrderError
from bot.validators import InputValidator, ValidationError
from bot.logging_config import logger


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure argument parser.
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot - Place market and limit orders",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a MARKET BUY order
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1
  
  # Place a LIMIT SELL order
  python -m bot.cli --symbol ETHUSDT --side SELL --type LIMIT --quantity 1.0 --price 1500.50
  
  # Place a STOP_MARKET order
  python -m bot.cli --symbol BNBUSDT --side BUY --type STOP_MARKET --quantity 10 --stop-price 300.00
        """
    )
    
    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading symbol (e.g., BTCUSDT, ETHUSDT)"
    )
    
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side"
    )
    
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type"
    )
    
    parser.add_argument(
        "--quantity",
        required=True,
        help="Order quantity (float)"
    )
    
    parser.add_argument(
        "--price",
        default=None,
        help="Limit price (required for LIMIT orders)"
    )
    
    parser.add_argument(
        "--stop-price",
        default=None,
        help="Stop price (required for STOP_MARKET orders)"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    return parser


def validate_and_place_order(args: argparse.Namespace) -> int:
    """
    Validate arguments and place order.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Validate all inputs
        logger.info("Starting order validation...")
        symbol, side, order_type, quantity, price, stop_price = (
            InputValidator.validate_order_params(
                symbol=args.symbol,
                side=args.side,
                order_type=args.order_type,
                quantity=args.quantity,
                price=args.price,
                stop_price=args.stop_price
            )
        )
        
        logger.info("Input validation successful")
        
        # Print order summary
        print("\n" + "=" * 60)
        print("ORDER SUMMARY")
        print("=" * 60)
        print(f"Symbol:        {symbol}")
        print(f"Side:          {side}")
        print(f"Type:          {order_type}")
        print(f"Quantity:      {quantity}")
        if price is not None:
            print(f"Price:         {price}")
        if stop_price is not None:
            print(f"Stop Price:    {stop_price}")
        print("=" * 60)
        print("Placing order on Binance Futures Testnet...")
        print("=" * 60)
        
        # Initialize client and order manager
        logger.info("Initializing Binance client...")
        client = BinanceClient()
        order_manager = OrderManager(client)
        
        # Place the order
        response = order_manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )
        
        # Print formatted response
        formatted_response = OrderManager.format_order_response(response)
        print(formatted_response)
        
        return 0
        
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        print(f"\n❌ VALIDATION ERROR: {str(e)}")
        return 1
        
    except BinanceClientError as e:
        logger.error(f"Client error: {str(e)}")
        print(f"\n❌ CLIENT ERROR: {str(e)}")
        return 1
        
    except OrderError as e:
        logger.error(f"Order error: {str(e)}")
        print(f"\n❌ ORDER ERROR: {str(e)}")
        return 1
        
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
        print("Please check the logs for more details.")
        return 1


def main():
    """Main entry point for the CLI."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Log startup
    logger.info("=" * 60)
    logger.info("Binance Futures Trading Bot - CLI Started")
    logger.info("=" * 60)
    logger.debug(f"Arguments: symbol={args.symbol}, side={args.side}, type={args.order_type}, qty={args.quantity}")
    
    # Validate and place order
    exit_code = validate_and_place_order(args)
    
    # Log shutdown
    logger.info("=" * 60)
    logger.info(f"CLI execution completed (exit code: {exit_code})")
    logger.info("=" * 60)
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
