import os
import time
import hmac
import hashlib
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BINANCE_API_KEY")
SECRET_KEY = os.getenv("BINANCE_SECRET_KEY")
BASE_URL = os.getenv("BASE_URL")


class BinanceClient:

    def __init__(self):
        self.api_key = API_KEY
        self.secret_key = SECRET_KEY
        self.base_url = BASE_URL
        self.headers = {
            "X-MBX-APIKEY": self.api_key
        }

    def sign_request(self, query_string):
        return hmac.new(
            self.secret_key.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()

    def place_order(self, symbol, side, order_type, quantity, price=None):

        endpoint = "/fapi/v1/order"
        url = self.base_url + endpoint

        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "timestamp": int(time.time() * 1000)
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        query_string = "&".join(
            [f"{key}={value}" for key, value in params.items()]
        )

        signature = self.sign_request(query_string)

        params["signature"] = signature

        response = requests.post(
            url,
            headers=self.headers,
            params=params
        )

        return response.json()