import argparse
import sys

from bot.client import BinanceAPIError, BinanceNetworkError
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import ValidationError, validate_cli_inputs


def build_parser():
    parser = argparse.ArgumentParser(description="Place Binance Futures Testnet MARKET or LIMIT orders")
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--order-type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Order price, required only for LIMIT orders")
    return parser


def print_order_summary(order):
    print("Order request:")
    print(f"  symbol: {order['symbol']}")
    print(f"  side: {order['side']}")
    print(f"  orderType: {order['order_type']}")
    print(f"  quantity: {order['quantity']}")
    print(f"  price: {order['price'] if order['price'] is not None else 'N/A'}")


def print_response_details(response):
    print("Order response:")
    print(f"  orderId: {response.get('orderId', 'N/A')}")
    print(f"  status: {response.get('status', 'N/A')}")
    print(f"  executedQty: {response.get('executedQty', 'N/A')}")
    print(f"  avgPrice: {response.get('avgPrice', 'N/A')}")


def main():
    parser = build_parser()
    args = parser.parse_args()
    logger = setup_logging()

    try:
        order = validate_cli_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        print_order_summary(order)
        logger.info("Placing %s %s order for %s", order["side"], order["order_type"], order["symbol"])

        response = place_order(
            symbol=order["symbol"],
            side=order["side"],
            order_type=order["order_type"],
            quantity=order["quantity"],
            price=order["price"],
            logger=logger,
        )

        print_response_details(response)
        print("Success: order placed")
        logger.info("Order placed: orderId=%s status=%s", response.get("orderId"), response.get("status"))
        return 0
    except ValidationError as exc:
        logger.error("Invalid input: %s", exc)
        print(f"Failure: invalid input: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        logger.error("Configuration error: %s", exc)
        print(f"Failure: configuration error: {exc}", file=sys.stderr)
        return 2
    except BinanceAPIError as exc:
        logger.error("API error: %s", exc)
        print(f"Failure: API error: {exc.message}", file=sys.stderr)
        return 1
    except BinanceNetworkError as exc:
        logger.error("Network error: %s", exc)
        print(f"Failure: network error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
