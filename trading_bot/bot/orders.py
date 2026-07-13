"""
Order placement logic.

Sits between the CLI and the client layer: takes already-validated order
parameters, prints a clean summary, calls the client, and normalizes the
response into a small dict the CLI can print/log consistently.
"""

from binance.client import Client

from bot.client import BinanceClientError, place_limit_order, place_market_order
from bot.logging_config import get_logger

logger = get_logger(__name__)


def print_order_request(order: dict) -> None:
    print("\n--- Order Request ---")
    print(f"Symbol:      {order['symbol']}")
    print(f"Side:        {order['side']}")
    print(f"Type:        {order['order_type']}")
    print(f"Quantity:    {order['quantity']}")
    if order["order_type"] == "LIMIT":
        print(f"Price:       {order['price']}")
    print("----------------------")


def print_order_response(response: dict) -> None:
    print("\n--- Order Response ---")
    print(f"Order ID:     {response.get('orderId', 'N/A')}")
    print(f"Status:       {response.get('status', 'N/A')}")
    print(f"Executed Qty: {response.get('executedQty', 'N/A')}")
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"Avg Price:    {avg_price}")
    print("-----------------------")


def execute_order(client: Client, order: dict) -> dict:
    """
    Place a MARKET or LIMIT order using the pre-validated `order` dict
    produced by bot.validators.validate_order_input.

    Returns the raw Binance API response. Raises BinanceClientError on
    failure (caller / CLI is responsible for the success/failure message).
    """
    print_order_request(order)

    if order["order_type"] == "MARKET":
        response = place_market_order(
            client, order["symbol"], order["side"], order["quantity"]
        )
    else:  # LIMIT
        response = place_limit_order(
            client, order["symbol"], order["side"], order["quantity"], order["price"]
        )

    print_order_response(response)
    return response
