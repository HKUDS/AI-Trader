import math
import os
import sys
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP

from pydantic import StrictFloat
from filelock import FileLock
from pathlib import Path
# Add project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
import json

from tools.general_tools import get_config_value, write_config_value
from tools.price_tools import (get_latest_position, get_open_prices,
                               get_yesterday_date,
                               get_yesterday_open_and_close_price,
                               get_yesterday_profit)

mcp = FastMCP("CryptoTradeTools")

def _resolve_signature_dir(signature: str) -> Path:
    """Resolve the base directory for a signature under the configured LOG_PATH."""
    log_path = get_config_value("LOG_PATH", "./data/agent_data")
    if os.path.isabs(log_path):
        return Path(log_path) / signature
    if log_path.startswith("./data/"):
        log_rel = log_path[7:]
    else:
        log_rel = log_path
    return Path(project_root) / "data" / log_rel / signature


def _resolve_position_file_path(signature: str) -> Path:
    """Resolve the position.jsonl path for a signature and ensure its directory exists."""
    position_file = _resolve_signature_dir(signature) / "position" / "position.jsonl"
    position_file.parent.mkdir(parents=True, exist_ok=True)
    return position_file


def _position_lock(signature: str):
    """Context manager for file-based lock to serialize position updates per signature."""
    base_dir = _resolve_signature_dir(signature)
    base_dir.mkdir(parents=True, exist_ok=True)
    return FileLock(base_dir / ".position.lock")



@mcp.tool()
def buy_crypto(symbol: str, amount: StrictFloat) -> Dict[str, Any]:
    """
    Buy cryptocurrency function

    This function simulates cryptocurrency buying operations, including the following steps:
    1. Get current position and operation ID
    2. Get cryptocurrency opening price for the day
    3. Validate buy conditions (sufficient cash)
    4. Update position (increase crypto quantity, decrease cash)
    5. Record transaction to position.jsonl file

    Args:
        symbol: Cryptocurrency symbol, such as "BTC-USDT", "ETH-USDT", etc.
        amount: Buy quantity, must be a positive float, indicating how many units to buy

    Returns:
        Dict[str, Any]:
          - Success: Returns new position dictionary (containing crypto quantity and cash balance)
          - Failure: Returns {"error": error message, ...} dictionary

    Raises:
        ValueError: Raised when SIGNATURE environment variable is not set

    Example:
        >>> result = buy_crypto("BTC-USDT", 0.05)
        >>> print(result)  # {"BTC-USDT": 0.05, "ETH-USDT": 1.2, "CASH": 5000.0, ...}
    """
    # Step 1: Get environment variables and basic information
    # Get signature (model name) from environment variable, used to determine data storage path
    signature = get_config_value("SIGNATURE")
    if signature is None:
        raise ValueError("SIGNATURE environment variable is not set")

    # Get current trading date from environment variable
    today_date = get_config_value("TODAY_DATE")

    # Fixed market type for crypto
    market = "crypto"

    # Amount validation for Crypto
    if isinstance(amount, bool):
        return {
            "error": f"Invalid amount format. Amount must be a number. You provided: {amount}",
            "symbol": symbol,
            "date": today_date,
        }
    try:
        amount = float(amount)  # Convert to float to allow decimals
    except (ValueError, TypeError):
        return {
            "error": f"Invalid amount format. Amount must be a number. You provided: {amount}",
            "symbol": symbol,
            "date": today_date,
        }

    if not math.isfinite(amount) or amount <= 0:
        return {
            "error": f"Amount must be positive. You tried to buy {amount} units.",
            "symbol": symbol,
            "amount": amount,
            "date": today_date,
        }

    # Step 2: Get current latest position and operation ID
    # Acquire lock for atomic read-modify-write on positions
    with _position_lock(signature):
        try:
            current_position, current_action_id = get_latest_position(today_date, signature)
        except Exception as e:
            print(e)
            print(today_date, signature)
            return {"error": f"Failed to load latest position: {e}", "symbol": symbol, "date": today_date}
        # Step 3: Get cryptocurrency opening price for the day
        try:
            this_symbol_price = get_open_prices(today_date, [symbol], market=market)[f"{symbol}_price"]
        except KeyError:
            return {
                "error": f"Symbol {symbol} not found! This action will not be allowed.",
                "symbol": symbol,
                "date": today_date,
            }
        if this_symbol_price is None or not math.isfinite(this_symbol_price) or this_symbol_price < 0:
            return {
                "error": f"Price data not available for {symbol} at {today_date}.",
                "symbol": symbol,
                "date": today_date,
                "market": market,
            }

        # Step 4: Validate buy conditions
        try:
            cash_left = current_position["CASH"] - this_symbol_price * amount
        except Exception as e:
            return {
                "error": f"Failed to compute cash after purchase: {e}",
                "symbol": symbol,
                "date": today_date,
                "price": this_symbol_price,
                "amount": amount,
                "position_keys": list(current_position.keys()),
            }

        if cash_left < 0:
            return {
                "error": "Insufficient cash! This action will not be allowed.",
                "required_cash": round(this_symbol_price * amount, 4),
                "cash_available": round(current_position.get("CASH", 0), 4),
                "symbol": symbol,
                "date": today_date,
            }

        # Step 5: Execute buy operation, update position
        new_position = current_position.copy()
        new_position["CASH"] = round(cash_left, 4)
        new_position[symbol] = round(new_position.get(symbol, 0) + amount, 4)

        # Step 6: Record transaction to position.jsonl file
        if not math.isfinite(new_position["CASH"]) or not math.isfinite(new_position[symbol]):
            return {"error": "Non-finite trade result", "symbol": symbol, "date": today_date}
        position_file_path = _resolve_position_file_path(signature)
        with open(position_file_path, "a") as f:
            print(
                f"Writing to position.jsonl: {json.dumps({'date': today_date, 'id': current_action_id + 1, 'this_action':{'action':'buy_crypto','symbol':symbol,'amount':amount},'positions': new_position})}"
            )
            f.write(
                json.dumps(
                    {
                        "date": today_date,
                        "id": current_action_id + 1,
                        "this_action": {"action": "buy_crypto", "symbol": symbol, "amount": amount},
                        "positions": new_position,
                    }
                )
                + "\n"
            )
        # Step 7: Return updated position
        write_config_value("IF_TRADE", True)
        print("IF_TRADE", get_config_value("IF_TRADE"))

    return new_position


@mcp.tool()
def sell_crypto(symbol: str, amount: StrictFloat) -> Dict[str, Any]:
    """
    Sell cryptocurrency function

    This function simulates cryptocurrency selling operations, including the following steps:
    1. Get current position and operation ID
    2. Get cryptocurrency opening price for the day
    3. Validate sell conditions (position exists, sufficient quantity)
    4. Update position (decrease crypto quantity, increase cash)
    5. Record transaction to position.jsonl file

    Args:
        symbol: Cryptocurrency symbol, such as "BTC-USDT", "ETH-USDT", etc.
        amount: Sell quantity, must be a positive float, indicating how many units to sell

    Returns:
        Dict[str, Any]:
          - Success: Returns new position dictionary (containing crypto quantity and cash balance)
          - Failure: Returns {"error": error message, ...} dictionary

    Raises:
        ValueError: Raised when SIGNATURE environment variable is not set

    Example:
        >>> result = sell_crypto("BTC-USDT", 0.05)
        >>> print(result)  # {"BTC-USDT": 0.0, "ETH-USDT": 1.2, "CASH": 15000.0, ...}
    """
    # Step 1: Get environment variables and basic information
    # Get signature (model name) from environment variable, used to determine data storage path
    signature = get_config_value("SIGNATURE")
    if signature is None:
        raise ValueError("SIGNATURE environment variable is not set")

    # Get current trading date from environment variable
    today_date = get_config_value("TODAY_DATE")

    # Fixed market type for crypto
    market = "crypto"

    # Amount validation for Crypto
    if isinstance(amount, bool):
        return {
            "error": f"Invalid amount format. Amount must be a number. You provided: {amount}",
            "symbol": symbol,
            "date": today_date,
        }
    try:
        amount = float(amount)  # Convert to float to allow decimals
    except (ValueError, TypeError):
        return {
            "error": f"Invalid amount format. Amount must be a number. You provided: {amount}",
            "symbol": symbol,
            "date": today_date,
        }

    if not math.isfinite(amount) or amount <= 0:
        return {
            "error": f"Amount must be positive. You tried to sell {amount} units.",
            "symbol": symbol,
            "amount": amount,
            "date": today_date,
        }

    # Step 2: Get current latest position and operation ID
    with _position_lock(signature):
        try:
            current_position, current_action_id = get_latest_position(today_date, signature)
        except Exception as e:
            print(e)
            print(today_date, signature)
            return {"error": f"Failed to load latest position: {e}",
                    "symbol": symbol,
                    "date": today_date}
        # Step 3: Get cryptocurrency opening price for the day
        try:
            this_symbol_price = get_open_prices(today_date, [symbol], market=market)[f"{symbol}_price"]
        except KeyError:
            return {
                "error": f"Symbol {symbol} not found! This action will not be allowed.",
                "symbol": symbol,
                "date": today_date,
            }
        if this_symbol_price is None or not math.isfinite(this_symbol_price) or this_symbol_price < 0:
            return {
                "error": f"Price data not available for {symbol} at {today_date}.",
                "symbol": symbol,
                "date": today_date,
                "market": market,
            }

        # Step 4: Validate sell conditions
        if symbol not in current_position:
            return {
                "error": f"No position for {symbol}! This action will not be allowed.",
                "symbol": symbol,
                "date": today_date,
            }

        if current_position[symbol] < amount:
            return {
                "error": "Insufficient crypto! This action will not be allowed.",
                "have": current_position.get(symbol, 0),
                "want_to_sell": amount,
                "symbol": symbol,
                "date": today_date,
            }

        # Step 5: Execute sell operation, update position
        new_position = current_position.copy()
        new_position[symbol] = round(new_position[symbol] - amount, 4)
        new_position["CASH"] = round(new_position.get("CASH", 0) + this_symbol_price * amount, 4)

        # Step 6: Record transaction to position.jsonl file
        if not math.isfinite(new_position["CASH"]) or not math.isfinite(new_position[symbol]):
            return {"error": "Non-finite trade result", "symbol": symbol, "date": today_date}
        position_file_path = _resolve_position_file_path(signature)
        with open(position_file_path, "a") as f:
            print(
                f"Writing to position.jsonl: {json.dumps({'date': today_date, 'id': current_action_id + 1, 'this_action':{'action':'sell_crypto','symbol':symbol,'amount':amount},'positions': new_position})}"
            )
            f.write(
                json.dumps(
                    {
                        "date": today_date,
                        "id": current_action_id + 1,
                        "this_action": {"action": "sell_crypto", "symbol": symbol, "amount": amount},
                        "positions": new_position,
                    }
                )
                + "\n"
            )

        # Step 7: Return updated position
        write_config_value("IF_TRADE", True)

    return new_position


if __name__ == "__main__":
    # new_result = buy_crypto("BTC-USDT", 0.05)
    # print(new_result)
    # new_result = sell_crypto("BTC-USDT", 0.05)
    # print(new_result)
    port = int(os.getenv("CRYPTO_HTTP_PORT", "8014"))
    mcp.run(transport="streamable-http", port=port)
