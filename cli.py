import argparse
from bot.orders import execute_order
from bot.validators import (
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price
)


def main():

    parser = argparse.ArgumentParser(
        description="Simple Binance Trading Bot CLI"
    )

    parser.add_argument("--symbol", required=True)
    parser.add_argument("--side", required=True)
    parser.add_argument("--type", required=True)
    parser.add_argument("--quantity", required=True)
    parser.add_argument("--price")

    args = parser.parse_args()

    try:

        validate_side(args.side)
        validate_order_type(args.type)
        validate_quantity(args.quantity)
        validate_price(args.type, args.price)

        print("\n----- ORDER REQUEST -----")
        print("Symbol:", args.symbol)
        print("Side:", args.side)
        print("Type:", args.type)
        print("Quantity:", args.quantity)
        print("Price:", args.price)

        response = execute_order(
            args.symbol,
            args.side,
            args.type,
            args.quantity,
            args.price
        )

        print("\n----- ORDER RESPONSE -----")
        print("Full API Response:", response)
        print("Order ID:", response.get("orderId"))
        print("Status:", response.get("status"))
        print("Executed Quantity:", response.get("executedQty"))
        print("Average Price:", response.get("avgPrice"))

        print("\nSUCCESS: Order processed")

    except Exception as e:

        print("\nERROR:", str(e))


if __name__ == "__main__":
    main()