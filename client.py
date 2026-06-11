import hashlib
import hmac
import os
import time
from urllib.parse import urlencode

import requests


BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Base exception for Binance client errors."""


class BinanceAPIError(BinanceClientError):
    """Raised when Binance returns an API error."""

    def __init__(self, status_code, message, payload=None):
        super().__init__(f"Binance API error ({status_code}): {message}")
        self.status_code = status_code
        self.message = message
        self.payload = payload


class BinanceNetworkError(BinanceClientError):
    """Raised when the request to Binance fails before a response is received."""


class BinanceClient:
    def __init__(self, api_key=None, api_secret=None, base_url=BASE_URL, timeout=10, logger=None):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logger
        self.session = requests.Session()

        if not self.api_key or not self.api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET environment variables must be set")

    def _sign_params(self, params):
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        signed_params = dict(params)
        signed_params["signature"] = signature
        return signed_params

    def _request(self, method, path, params=None):
        request_params = dict(params or {})
        request_params["timestamp"] = int(time.time() * 1000)
        signed_params = self._sign_params(request_params)
        url = f"{self.base_url}{path}"
        headers = {"X-MBX-APIKEY": self.api_key}

        safe_params = {key: value for key, value in signed_params.items() if key != "signature"}
        if self.logger:
            self.logger.debug("Binance request %s %s params=%s", method, path, safe_params)

        try:
            response = self.session.request(
                method,
                url,
                params=signed_params,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise BinanceNetworkError(f"Network failure while calling Binance: {exc}") from exc

        try:
            data = response.json()
        except ValueError:
            data = None

        if response.status_code >= 400:
            message = response.text
            if isinstance(data, dict):
                message = data.get("msg", message)
            raise BinanceAPIError(response.status_code, message, data)

        if isinstance(data, dict) and data.get("code", 0) < 0:
            raise BinanceAPIError(response.status_code, data.get("msg", "Unknown Binance error"), data)

        if self.logger:
            self.logger.debug("Binance response status=%s body=%s", response.status_code, data)

        return data

    def create_order(self, **params):
        return self._request("POST", "/fapi/v1/order", params)

