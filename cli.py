import argparse
import sys
import os
from bot.logging_config import setup_logging
from bot.validators import validate_inputs
from bot.client import BinanceFuturesTestnetClient
from bot.orders import OrderManager

def parse_env_file(filepath=".env"):
    """Manually parses key-value pairings from local .env config files."""
    env_vars = {}
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    # Clean out possible surrounding quotation marks or whitespace characters
                    env_vars[key.strip()] = val.strip().strip('"').strip("'")
    return env_vars

def main():
    setup_logging()
    
    env = parse_env_file()
    api_key = env.get("BINANCE_API_KEY")
    api_secret = env.get("BINANCE_API_SECRET")
    
    if not api_key or not api_secret or "your_" in api_key:
        print("\n[ERROR] Valid environment credentials missing inside '.env' file!", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Binance Futures Testnet CLI Execution Tool.")
    parser.add_argument("--symbol", required=True, help="Trading ticker pair (e.g., BTCUSDT)")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="BUY or SELL")
    parser.add_argument("--type", required=True, choices=["MARKET", "LIMIT", "market", "limit"], help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, type=float, help="Trade unit volume")
    parser.add_argument("--price", type=float, default=None, help="Execution target asset price (Required for LIMIT)")

    args = parser.parse_args()

    symbol = args.symbol.upper()
    side = args.side.upper()
    order_type = args.type.upper()
    quantity = args.quantity
    price = args.price

    try:
        validate_inputs(symbol, side, order_type, quantity, price)
    except ValueError as ve:
        print(f"\n[Validation Error] Input bounds failure: {ve}\n", file=sys.stderr)
        sys.exit(1)

    try:
        client = BinanceFuturesTestnetClient(api_key=api_key, api_secret=api_secret)
        order_manager = OrderManager(client)
        
        print("\n" + "="*50)
        print("ORDER REQUEST SUMMARY")
        print("="*50)
        print(f"Target Pair  : {symbol}")
        print(f"Action Side  : {side}")
        print(f"Order Type   : {order_type}")
        print(f"Quantity Lots: {quantity}")
        if price:
            print(f"Target Price : {price} USDT")
        print("="*50)

        response = order_manager.place_order(symbol, side, order_type, quantity, price)
        
        print("\n[SUCCESS] Order processed successfully by the matching engine.")
        print("\n------------------------------")
        print("ORDER RESPONSE DETAILS")
        print("------------------------------")
        print(f"Order ID        : {response.get('orderId')}")
        print(f"Status Flags    : {response.get('status')}")
        print(f"Executed Lots   : {response.get('executedQty')}")
        print(f"Avg Fill Price  : {response.get('avgPrice', '0.0')} USDT")
        print("------------------------------\n")
        
    except Exception as e:
        print(f"\n[FAILURE] Execution sequence terminated prematurely.", file=sys.stderr)
        print(f"Reason: {e}\n", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()