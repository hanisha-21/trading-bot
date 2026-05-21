import logging
from typing import Dict, Any
from bot.client import BinanceFuturesTestnetClient

logger = logging.getLogger("OrderManager")

class OrderManager:
    """Constructs explicit payloads for execution routing by the Client layer."""
    
    def __init__(self, client: BinanceFuturesTestnetClient):
        self.client = client
        self.endpoint = "/fapi/v1/order"

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> Dict[str, Any]:
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": str(quantity),
            "timeInForce": "GTC" if order_type.upper() == "LIMIT" else None
        }
        
        # Eliminate fields carrying None values
        params = {k: v for k, v in params.items() if v is not None}

        if order_type.upper() == "LIMIT" and price is not None:
            params["price"] = str(price)

        logger.info(f"Preparing to place {side} {order_type} order for {quantity} {symbol}.")
        return self.client.send_signed_request("POST", self.endpoint, params)