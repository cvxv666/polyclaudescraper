#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PnL Fetcher Module
==================
Fetches trader all-time PnL from Polymarket's PnL subgraph.

The PnL subgraph tracks realized and unrealized profits/losses per position.
This module aggregates positions by wallet to get total all-time PnL.
"""

import sys
import os

if sys.platform == "win32":
    os.system("")

import requests
from typing import Dict, Optional
from decimal import Decimal

# PnL Subgraph endpoint
PNL_SUBGRAPH = "https://api.goldsky.com/api/public/project_cl6mb8i9h0003e201j6li0diw/subgraphs/pnl-subgraph/0.0.14/gn"

# Polymarket uses 6 decimal places for USDC (like $1.00 = 1000000)
USDC_DECIMALS = 6


def safe_print(msg: str) -> None:
    """Print with encoding fallback for Windows."""
    try:
        print(msg)
    except UnicodeEncodeError:
        msg = msg.encode('cp1251', errors='replace').decode('cp1251')
        print(msg)


def convert_to_usdc(raw_value: str) -> float:
    """
    Convert raw subgraph value to USDC.

    Args:
        raw_value: String value from subgraph (e.g., "153505378099915")

    Returns:
        USD value as float
    """
    if not raw_value or raw_value == "0":
        return 0.0

    try:
        # The subgraph returns values in USDC units (6 decimals)
        value = Decimal(raw_value) / (10 ** USDC_DECIMALS)
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def fetch_wallet_pnl(wallet_address: str) -> Optional[float]:
    """
    Fetch total realized PnL for a wallet address.

    Args:
        wallet_address: Ethereum wallet address (with or without 0x prefix)

    Returns:
        Total realized PnL in USD, or None if not found/error
    """
    # Ensure 0x prefix
    if not wallet_address.startswith("0x"):
        wallet_address = "0x" + wallet_address

    # GraphQL query to get all user positions for this wallet
    query = """
    query GetUserPositions($user: String!) {
      userPositions(where: { user: $user }) {
        id
        user {
          id
        }
        tokenId
        amount
        avgPrice
        realizedPnl
        totalBought
      }
    }
    """

    try:
        response = requests.post(
            PNL_SUBGRAPH,
            json={"query": query, "variables": {"user": wallet_address.lower()}},
            headers={"Content-Type": "application/json"},
            timeout=15
        )
        response.raise_for_status()

        data = response.json()

        if "errors" in data:
            # Schema or query error
            return None

        positions = data.get("data", {}).get("userPositions", [])

        if not positions:
            # No positions found for this wallet
            return None

        # Aggregate realized PnL across all positions
        total_pnl_raw = sum(
            Decimal(pos.get("realizedPnl", "0") or "0")
            for pos in positions
        )

        total_pnl = float(total_pnl_raw / (10 ** USDC_DECIMALS))

        return total_pnl

    except requests.RequestException as e:
        safe_print(f"  Warning: Failed to fetch PnL for {wallet_address}: {e}")
        return None
    except Exception as e:
        safe_print(f"  Warning: Error parsing PnL data: {e}")
        return None


def batch_fetch_pnl(wallet_addresses: list[str]) -> Dict[str, Optional[float]]:
    """
    Fetch PnL for multiple wallet addresses.

    Args:
        wallet_addresses: List of wallet addresses

    Returns:
        Dictionary mapping wallet address to PnL value
    """
    results = {}

    for wallet in wallet_addresses:
        pnl = fetch_wallet_pnl(wallet)
        results[wallet] = pnl

    return results


if __name__ == "__main__":
    # Test with some example wallets
    test_wallets = [
        "0x57ea53b3cf624d1030b2d5f62ca93f249adc95ba",
        "0xe20a1538293903b746ffe6c4ce2d5c3c0300e469",
        "0x0000000000000000000000000000000000000000",  # Invalid/empty
    ]

    print("Testing PnL Fetcher")
    print("=" * 50)

    for wallet in test_wallets:
        print(f"\nWallet: {wallet}")
        pnl = fetch_wallet_pnl(wallet)

        if pnl is not None:
            print(f"  Total Realized PnL: ${pnl:,.2f}")
        else:
            print(f"  No PnL data found")
