from bot.client import BinanceClient
from bot.logging_config import setup_logger

logger = setup_logger()

client = BinanceClient()


def execute_order(symbol, side, order_type, quantity, price=None):

    logger.info("Sending order request")

    logger.info(
        f"Symbol={symbol}, Side={side}, Type={order_type}, Quantity={quantity}, Price={price}"
    )

    response = client.place_order(
        symbol,
        side,
        order_type,
        quantity,
        price
    )

    logger.info(f"Response: {response}")

    return response