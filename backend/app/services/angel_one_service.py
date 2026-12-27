import os

import pyotp
from dotenv import load_dotenv
from SmartApi import SmartConnect


load_dotenv()


class AngelOneService:

    def __init__(self):
        self.api_key = os.getenv("ANGEL_API_KEY")
        self.client_code = os.getenv("ANGEL_CLIENT_CODE")
        self.pin = os.getenv("ANGEL_PIN")
        self.totp_secret = os.getenv("ANGEL_TOTP_SECRET")

        self.client = None

    def connect(self):

        credentials = [
            self.api_key,
            self.client_code,
            self.pin,
            self.totp_secret
        ]

        if not all(credentials):
            raise RuntimeError(
                "Angel One credentials are missing from .env"
            )

        try:
            self.client = SmartConnect(
                api_key=self.api_key
            )

            totp = pyotp.TOTP(
                self.totp_secret
            ).now()

            response = self.client.generateSession(
                self.client_code,
                self.pin,
                totp
            )

            if not response or not response.get("status"):
                raise RuntimeError(
                    "Angel One authentication was unsuccessful."
                )

            return {
                "status": "connected",
                "broker": "Angel One",
                "message": "Authentication successful"
            }

        except Exception as exc:
            self.client = None

            if isinstance(exc, RuntimeError):
                raise

            raise RuntimeError(
                "Unable to authenticate with Angel One. "
                "Check your credentials, TOTP and API access."
            ) from exc

    def get_historical_candles(
        self,
        exchange,
        instrument_token,
        interval,
        fromdate,
        todate
    ):

        if self.client is None:
            self.connect()

        historical_params = {
            "exchange": exchange,
            "symboltoken": instrument_token,
            "interval": interval,
            "fromdate": fromdate.strftime("%Y-%m-%d %H:%M"),
            "todate": todate.strftime("%Y-%m-%d %H:%M")
        }

        print("Requesting historical data:")
        print({
            "exchange": exchange,
            "symboltoken": instrument_token,
            "interval": interval,
            "fromdate": historical_params["fromdate"],
            "todate": historical_params["todate"]
        })

        response = self.client.getCandleData(
            historical_params
        )

        print("Angel One response status:", response.get("status"))
        print("Angel One response message:", response.get("message"))
        print("Angel One error code:", response.get("errorcode"))

        if not response or response.get("status") is not True:
            raise RuntimeError(
                f"Angel One error: "
                f"{response.get('errorcode')} - "
                f"{response.get('message')}"
            )

        return response.get("data") or []


    def search_scrip(self, exchange, searchscrip):

        if self.client is None:
            self.connect()

        response = self.client.searchScrip(
            exchange,
            searchscrip
        )

        if not response or response.get("status") is not True:
            raise RuntimeError(
                f"Angel One search failed: "
                f"{response.get('message') if response else 'No response'}"
            )

        return response.get("data") or []