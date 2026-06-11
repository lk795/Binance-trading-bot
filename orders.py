from bot.client import BinanceClient


def place_order(symbol, side, order_type, quantity, price=None, client=None, logger=None):
    order_type = order_type.upper()
    order_params = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": order_type,
        "quantity": str(quantity),
        "newOrderRespType": "RESULT",
    }

    if order_type == "LIMIT":
        order_params["price"] = str(price)
        order_params["timeInForce"] = "GTC"
    elif order_type != "MARKET":
        raise ValueError("order_type must be MARKET or LIMIT")

    binance_client = client or BinanceClient(logger=logger)
    return binance_client.create_order(**order_params)

