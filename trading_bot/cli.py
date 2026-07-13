#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Example usage:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
"""

import argparse
import sys

from bot.client import BinanceClientError, build_client
from bot.logging_config import get_logger
from bot.orders import execute_order
from bot.validators import ValidationError, validate_order_input

logger = get_logger(__name__)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument(
        "--type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"],
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.01")
    parser.add_argument(
        "--price", required=False, default=None,
        help="Limit price. Required when --type LIMIT is used.",
    )
    return parser


def main(argv=None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        order = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"\n[FAILED] Invalid input: {exc}")
        return 1

    try:
        client = build_client()
    except BinanceClientError as exc:
        logger.error("Client setup failed: %s", exc)
        print(f"\n[FAILED] Could not set up Binance client: {exc}")
        return 1

    try:
        execute_order(client, order)
    except BinanceClientError as exc:
        print(f"\n[FAILED] Order was not placed: {exc}")
        return 1
    except Exception as exc:  # network failures, unexpected errors
        logger.exception("Unexpected error while placing order.")
        print(f"\n[FAILED] Unexpected error: {exc}")
        return 1

    print("\n[SUCCESS] Order placed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
