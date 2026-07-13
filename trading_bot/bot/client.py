"""
Thin wrapper around python-binance's Client, scoped to Binance Futures
Testnet (USDT-M).

Keeping this as its own layer means the CLI/orders code never talks to
python-binance directly -- if the underlying library or API changes,
only this file needs updating.
"""

import os

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.logging_config import get_logger

logger = get_logger(__name__)

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance client cannot be created or a call fails
    in a way the caller should handle gracefully."""


def build_client() -> Client:
    """
    Build and return a python-binance Client configured for Futures Testnet.

    Credentials are read from environment variables so they are never
    hardcoded or committed:
        BINANCE_TESTNET_API_KEY
        BINANCE_TESTNET_API_SECRET
    """
    api_key = os.getenv("BINANCE_TESTNET_API_KEY")
    api_secret = os.getenv("BINANCE_TESTNET_API_SECRET")

    if not api_key or not api_secret:
        raise BinanceClientError(
            "Missing API credentials. Set BINANCE_TESTNET_API_KEY and "
            "BINANCE_TESTNET_API_SECRET as environment variables."
        )

    logger.debug("Initializing Binance client for Futures Testnet.")
    client = Client(api_key, api_secret, testnet=True)

    # Some python-binance versions need the futures base URL set explicitly
    # even when testnet=True is passed above; this guarantees we never
    # accidentally hit the live futures endpoint.
    client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

    return client


def place_market_order(client: Client, symbol: str, side: str, quantity) -> dict:
    logger.info("Placing MARKET order | symbol=%s side=%s qty=%s", symbol, side, quantity)
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=str(quantity),
        )
        logger.info("MARKET order response: %s", response)
        return response
    except (BinanceAPIException, BinanceRequestException) as exc:
        logger.error("MARKET order failed | symbol=%s side=%s qty=%s | error=%s",
                      symbol, side, quantity, exc)
        raise BinanceClientError(str(exc)) from exc


def place_limit_order(client: Client, symbol: str, side: str, quantity, price) -> dict:
    logger.info(
        "Placing LIMIT order | symbol=%s side=%s qty=%s price=%s",
        symbol, side, quantity, price,
    )
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            timeInForce="GTC",
            quantity=str(quantity),
            price=str(price),
        )
        logger.info("LIMIT order response: %s", response)
        return response
    except (BinanceAPIException, BinanceRequestException) as exc:
        logger.error(
            "LIMIT order failed | symbol=%s side=%s qty=%s price=%s | error=%s",
            symbol, side, quantity, price, exc,
        )
        raise BinanceClientError(str(exc)) from exc
