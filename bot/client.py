import hmac
import hashlib
import time
import logging
import requests
from typing import Dict, Any

logger = logging.getLogger("BinanceClient")

class BinanceFuturesTestnetClient:
    """Handles signed communication with Binance Futures Testnet."""
    
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("API Key and Secret Key must be provided.")
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()
        self.headers = {"X-MBX-APIKEY": self.api_key}

    def _generate_signature(self, query_string: str) -> str:
        """Signs the query string using the HMAC-SHA256 protocol."""
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def send_signed_request(self, method: str, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Injects millisecond timestamp, calculates signature, and dispatches requests."""
        url = f"{self.BASE_URL}{endpoint}"
        
        payload = params.copy()
        payload["timestamp"] = int(time.time() * 1000)
        
        # Format dictionary parameters into an exact URL query parameter string
        query_string = "&".join([f"{k}={v}" for k, v in payload.items()])
        signature = self._generate_signature(query_string)
        query_string += f"&signature={signature}"

        logger.info(f"Sending {method} request to {endpoint}")
        
        try:
            if method.upper() == "POST":
                response = requests.post(url, params=query_string, headers=self.headers, timeout=10)
            else:
                response = requests.get(url, params=query_string, headers=self.headers, timeout=10)
                
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.HTTPError:
            try:
                error_data = response.json()
                msg = f"Binance API Error Code {error_data.get('code')}: {error_data.get('msg')}"
            except Exception:
                msg = f"HTTP Network Error occurred: {response.text}"
            logger.error(msg)
            raise RuntimeError(msg)
        except requests.exceptions.RequestException as net_err:
            logger.error(f"Network transport level connection failure: {net_err}")
            raise RuntimeError(f"Network failure: {net_err}")