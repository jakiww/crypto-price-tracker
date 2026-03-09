#!/usr/bin/env python3
"""CLI crypto price tracker using CoinGecko."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"
TIMEOUT_SECONDS = 10


@dataclass
class CoinResult:
    coin_id: str
    symbol: str
    name: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Track cryptocurrency prices in USD using CoinGecko"
    )
    parser.add_argument(
        "coins",
        nargs="*",
        help="Coin names (example: bitcoin ethereum solana)",
    )
    return parser.parse_args()


def get_coin_names(user_args: list[str]) -> list[str]:
    if user_args:
        return [coin.strip() for coin in user_args]

    coin_input = input("Enter coin names separated by space: ").strip()

    if not coin_input:
        raise ValueError("Coin names cannot be empty.")

    return coin_input.split()


def fetch_json(path: str, params: dict[str, str]) -> dict:
    query = urlencode(params)
    url = f"{COINGECKO_BASE_URL}{path}?{query}"

    with urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def search_coin(coin_query: str) -> CoinResult:
    data = fetch_json("/search", {"query": coin_query})

    coins = data.get("coins", [])

    if not coins:
        raise LookupError(f"No coin found for query: {coin_query}")

    coin = coins[0]

    return CoinResult(
        coin_id=coin["id"],
        symbol=coin["symbol"].upper(),
        name=coin["name"],
    )


def get_usd_price(coin_id: str) -> float:
    data = fetch_json("/simple/price", {"ids": coin_id, "vs_currencies": "usd"})

    usd_price = data.get(coin_id, {}).get("usd")

    if usd_price is None:
        raise LookupError(f"USD price unavailable for coin id: {coin_id}")

    return float(usd_price)


def format_price_output(coin: CoinResult, price_usd: float) -> str:
    return f"{coin.symbol:<6} ${price_usd:,.6f}"


def main() -> int:
    args = parse_args()

    try:
        coin_queries = get_coin_names(args.coins)

        print("\nCrypto Price Tracker (CoinGecko)")
        print("-" * 40)

        for query in coin_queries:
            coin = search_coin(query)
            price_usd = get_usd_price(coin.coin_id)

            print(format_price_output(coin, price_usd))

        print("-" * 40)

        return 0

    except (HTTPError, URLError, json.JSONDecodeError, LookupError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())