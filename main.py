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
    parser.add_argument("coin", nargs="?", help="Coin name (e.g., bitcoin, ethereum)")
    return parser.parse_args()


def get_coin_name(user_arg: str | None) -> str:
    if user_arg:
        return user_arg.strip()
    coin = input("Enter coin name: ").strip()
    if not coin:
        raise ValueError("Coin name cannot be empty.")
    return coin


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

    lowered = coin_query.lower()
    match = next(
        (
            coin
            for coin in coins
            if coin.get("id", "").lower() == lowered
            or coin.get("name", "").lower() == lowered
            or coin.get("symbol", "").lower() == lowered
        ),
        coins[0],
    )

    return CoinResult(
        coin_id=match["id"],
        symbol=match.get("symbol", "").upper(),
        name=match.get("name", match["id"]),
    )


def get_usd_price(coin_id: str) -> float:
    data = fetch_json("/simple/price", {"ids": coin_id, "vs_currencies": "usd"})
    usd_price = data.get(coin_id, {}).get("usd")
    if usd_price is None:
        raise LookupError(f"USD price unavailable for coin id: {coin_id}")
    return float(usd_price)


def format_price_output(coin: CoinResult, price_usd: float) -> str:
    line = "=" * 44
    return (
        f"\n{line}\n"
        f"  Crypto Price Tracker (CoinGecko)\n"
        f"{line}\n"
        f"  Coin   : {coin.name} ({coin.symbol})\n"
        f"  ID     : {coin.coin_id}\n"
        f"  Price  : ${price_usd:,.6f} USD\n"
        f"{line}\n"
    )


def main() -> int:
    args = parse_args()
    try:
        coin_query = get_coin_name(args.coin)
        coin = search_coin(coin_query)
        price_usd = get_usd_price(coin.coin_id)
        print(format_price_output(coin, price_usd))
        return 0
    except (HTTPError, URLError, json.JSONDecodeError, LookupError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())