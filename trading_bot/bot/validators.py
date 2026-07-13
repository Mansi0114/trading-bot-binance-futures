"""
Input validation helpers.

Keeping validation separate from the CLI and client layers makes it easy
to unit test and reuse (e.g., if a web UI is added later).
"""

from decimal import Decimal, InvalidOperation

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(Exception):
    """Raised when user-supplied input fails validation."""


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}': must be alphanumeric (e.g. BTCUSDT).")
    if len(symbol) < 5:
        raise ValidationError(f"Invalid symbol '{symbol}': too short to be a valid trading pair.")
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}': must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}': must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity) -> Decimal:
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation as exc:
        raise ValidationError(f"Invalid quantity '{quantity}': must be a number.") from exc
    if qty <= 0:
        raise ValidationError(f"Invalid quantity '{quantity}': must be greater than zero.")
    return qty


def validate_price(price, order_type: str) -> Decimal | None:
    if order_type == "MARKET":
        return None
    if price is None:
        raise ValidationError("Price is required for LIMIT orders.")
    try:
        price_dec = Decimal(str(price))
    except InvalidOperation as exc:
        raise ValidationError(f"Invalid price '{price}': must be a number.") from exc
    if price_dec <= 0:
        raise ValidationError(f"Invalid price '{price}': must be greater than zero.")
    return price_dec


def validate_order_input(symbol: str, side: str, order_type: str, quantity, price=None) -> dict:
    """Run all validators and return a clean, normalized dict of order params."""
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_qty = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "order_type": clean_type,
        "quantity": clean_qty,
        "price": clean_price,
    }
