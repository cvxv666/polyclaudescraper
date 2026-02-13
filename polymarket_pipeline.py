#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Polymarket Event Data Pipeline
===============================
Lightweight, content-oriented data pipeline for fetching Polymarket event data
for social media content creation.

Input: Polymarket event URL (e.g., https://polymarket.com/event/will-bitcoin-reach-100k)
Output: holders_<event_id>.csv and holders_<event_id>.json

Prioritizes: Speed > Repeatability > Clarity > Perfect On-Chain Accuracy
"""

import sys
import os

# Configure UTF-8 encoding for Windows console
if sys.platform == "win32":
    os.system("")  # Enable ANSI escape sequences on Windows

import requests
import json
import csv
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from urllib.parse import urlparse

# Import display utilities
try:
    from display_utils import (display_holders_table, display_summary_stats, display_insights, display_event_banner,
                               set_terminal_colors)
    HAS_DISPLAY = True
except ImportError:
    HAS_DISPLAY = False

# Import HTML export
try:
    from html_export import export_html as he
    HAS_HTML = True
except ImportError:
    HAS_HTML = False

# Import chart generation
try:
    from chart_generator import generate_all_charts
    HAS_CHARTS = True
except ImportError:
    HAS_CHARTS = False

# Import theme manager
try:
    from theme_manager import load_theme, get_current_theme, list_themes, get_terminal_colors, get_html_colors, get_chart_colors
    HAS_THEMES = True
except ImportError:
    HAS_THEMES = False


def safe_print(msg: str) -> None:
    """Print with encoding fallback for Windows."""
    try:
        print(msg)
    except UnicodeEncodeError:
        # Replace problematic characters
        msg = msg.encode('cp1251', errors='replace').decode('cp1251')
        print(msg)


# API Endpoints
GAMMA_MARKETS_API = "https://gamma-api.polymarket.com/markets"
HOLDERS_API = "https://data-api.polymarket.com/holders"
PNL_SUBGRAPH = "https://api.goldsky.com/api/public/project_cl6mb8i9h0003e201j6li0diw/subgraphs/pnl-subgraph/0.0.14/gn"


@dataclass
class Holder:
    """Data class representing a token holder."""
    outcome: str  # "YES" or "NO"
    holder: str  # Shortened wallet address: 0x1234...abcd
    shares_held: int  # Integer number of shares
    trader_all_time_pnl: Optional[float]  # USD PnL if available
    pnl_display: str  # Formatted PnL string
    source: str  # "api", "on-chain", or "scraped"
    username: Optional[str] = None  # Polymarket username if public
    wallet_address: Optional[str] = None  # Full wallet address for PnL lookup


def shorten_address(address: str, chars: int = 4) -> str:
    """Shorten an Ethereum address to 0x1234...abcd format."""
    if not address or len(address) < 9:
        return address
    return f"{address[:2+chars]}...{address[-chars:]}"


def format_pnl(pnl: Optional[float]) -> str:
    """Format PnL value for display (e.g., +$740K, -$1.2M)."""
    if pnl is None:
        return "N/A"

    abs_pnl = abs(pnl)
    sign = "+" if pnl >= 0 else "-"

    if abs_pnl >= 1_000_000:
        return f"{sign}${abs_pnl/1_000_000:.1f}M"
    elif abs_pnl >= 1_000:
        return f"{sign}${abs_pnl/1_000:.0f}K"
    else:
        return f"{sign}${abs_pnl:.0f}"


def extract_slug_from_url(url: str) -> str:
    """Extract market slug from Polymarket URL."""
    # Handle URLs like:
    # - https://polymarket.com/event/will-bitcoin-reach-100k
    # - https://polymarket.com/event/{event_slug}/{market_slug}
    # - https://polymarket.com/event?slug=will-bitcoin-reach-100k
    parsed = urlparse(url)

    if "/event/" in url:
        # Extract from path - get the last segment (market slug)
        # This handles both single and multi-segment paths
        path_parts = parsed.path.strip('/').split('/')
        if len(path_parts) >= 2 and path_parts[0] == 'event':
            # Return the last segment (market slug)
            return path_parts[-1]
    elif "slug=" in url:
        # Extract from query parameter
        match = re.search(r"slug=([^&]+)", url)
        if match:
            return match.group(1)

    raise ValueError(f"Could not extract slug from URL: {url}")


def fetch_event_data(event_url: str) -> Dict[str, Any]:
    """
    Fetch market metadata from Polymarket event URL.

    Args:
        event_url: Polymarket event URL

    Returns:
        Dictionary with market metadata including:
        - condition_id: Market identifier for querying holders
        - question: Market question/title
        - description: Market description
        - end_date: Market end date
        - market_id: Internal market ID
    """
    slug = extract_slug_from_url(event_url)

    # Query Gamma API for market data
    params = {"slug": slug}
    response = requests.get(GAMMA_MARKETS_API, params=params, timeout=10)
    response.raise_for_status()

    markets = response.json()

    if not markets:
        raise ValueError(f"No market found for slug: {slug}")

    market = markets[0]

    return {
        "condition_id": market.get("conditionId"),
        "question": market.get("question"),
        "description": market.get("description", ""),
        "end_date": market.get("endDate"),
        "market_id": market.get("id"),
        "slug": slug,
    }


def get_outcome_holders(condition_id: str, top_n: int = 10) -> List[Holder]:
    """
    Fetch top holders for YES and NO outcomes.

    Args:
        condition_id: Polymarket condition ID
        top_n: Number of top holders to return per outcome

    Returns:
        List of Holder objects with top holders for YES and NO
    """
    if not condition_id:
        raise ValueError("condition_id is required")

    # Query holders API
    params = {"market": condition_id, "limit": 100}
    response = requests.get(HOLDERS_API, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()

    holders = []

    # The API returns data in format: [{"token": "...", "holders": [...]}]
    for token_data in data:
        token_id = token_data.get("token")
        token_holders = token_data.get("holders", [])

        # Determine outcome from token structure or outcomeIndex in holders
        for holder_data in token_holders:
            outcome_index = holder_data.get("outcomeIndex", 0)
            outcome = "YES" if outcome_index == 0 else "NO"

            # Extract data
            wallet = holder_data.get("proxyWallet", "")
            shares = holder_data.get("amount", 0)
            username = holder_data.get("name") or holder_data.get("pseudonym")
            display_public = holder_data.get("displayUsernamePublic", False)

            holder = Holder(
                outcome=outcome,
                holder=shorten_address(wallet),
                shares_held=int(shares),
                trader_all_time_pnl=None,  # To be enriched
                pnl_display="N/A",
                source="api",
                username=username if display_public and username else None,
                wallet_address=wallet,  # Store full address for PnL lookup
            )

            holders.append(holder)

    # Sort by shares held and take top N per outcome
    holders.sort(key=lambda h: h.shares_held, reverse=True)

    # Group by outcome and take top N
    yes_holders = [h for h in holders if h.outcome == "YES"][:top_n]
    no_holders = [h for h in holders if h.outcome == "NO"][:top_n]

    return yes_holders + no_holders


def enrich_with_pnl(holders: List[Holder], top_n: int = 10) -> List[Holder]:
    """
    Enrich holders with trader all-time PnL by scraping Polymarket profile pages.

    This is more reliable than the subgraph approach because:
    - No GraphQL query timeouts
    - Shows the same data users see on the website
    - Works for any wallet address

    Args:
        holders: List of Holder objects with wallet_address field
        top_n: Target number of holders per outcome after filtering

    Returns:
        Enriched Holder objects with PnL data if available, trimmed to top_n per outcome
    """
    import re

    # Extract unique wallet addresses
    wallets = list(set(
        h.wallet_address for h in holders
        if h.wallet_address and h.wallet_address != "0x0000000000000000000000000000000000000000"
    ))

    if not wallets:
        safe_print("  No valid wallets to enrich with PnL")
        return holders

    safe_print(f"  Fetching PnL for {len(wallets)} unique wallets...")

    wallet_pnl = {}
    enriched_count = 0

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    # Pattern to extract PnL from profile page JSON
    pnl_pattern = r'"data":\{"amount":([-\d.]+),"pnl":([-\d.]+),"realized":([-\d.]+),"unrealized":([-\d.]+)\}'

    for i, wallet in enumerate(wallets, 1):
        safe_print(f"    [{i}/{len(wallets)}] Fetching {wallet[:10]}...")

        # Ensure 0x prefix
        if not wallet.startswith("0x"):
            wallet = "0x" + wallet

        url = f"https://polymarket.com/@{wallet}"

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            # Extract PnL from embedded JSON
            matches = re.findall(pnl_pattern, response.text)

            if matches:
                amount, pnl, realized, unrealized = matches[0]
                pnl_value = float(pnl)
                wallet_pnl[wallet] = pnl_value
                enriched_count += 1

        except requests.Timeout:
            safe_print(f"      Timed out")
        except requests.RequestException as e:
            safe_print(f"      Failed: {e}")
        except (ValueError, IndexError) as e:
            safe_print(f"      Parse error: {e}")

    # Enrich holders
    for holder in holders:
        if not holder.wallet_address:
            continue

        if holder.wallet_address in wallet_pnl:
            pnl_usd = wallet_pnl[holder.wallet_address]
            holder.trader_all_time_pnl = pnl_usd
            holder.pnl_display = format_pnl(pnl_usd)

    safe_print(f"  Enriched {enriched_count}/{len(wallets)} holders with PnL data")

    # Filter out holders with large positions but no PnL/username (likely invalid/burn addresses)
    filtered = [h for h in holders if not (h.shares_held > 100_000 and not h.trader_all_time_pnl and not h.username)]
    removed = len(holders) - len(filtered)

    if removed > 0:
        removed_addrs = [h.holder for h in holders if h not in filtered and h.shares_held > 100_000]
        safe_print(f"  ⚠️  Filtered {removed} invalid holder(s) with no PnL/username: {', '.join(removed_addrs)}")

    # Trim to exactly top_n per outcome
    yes_holders = [h for h in filtered if h.outcome == "YES"]
    no_holders = [h for h in filtered if h.outcome == "NO"]

    yes_trimmed = yes_holders[:top_n] if len(yes_holders) > top_n else yes_holders
    no_trimmed = no_holders[:top_n] if len(no_holders) > top_n else no_holders

    total_trimmed = len(yes_holders) + len(no_holders) - (len(yes_trimmed) + len(no_trimmed))
    if total_trimmed > 0:
        safe_print(f"  ✂ Trimmed to {top_n} per outcome: {len(yes_trimmed)} YES, {len(no_trimmed)} NO")

    return yes_trimmed + no_trimmed


def format_for_content(holders: List[Holder]) -> List[Dict[str, Any]]:
    """
    Format holder data for content export.

    Args:
        holders: List of Holder objects

    Returns:
        List of dictionaries ready for CSV/JSON export
    """
    return [
        {
            "outcome": h.outcome,
            "holder": h.holder,
            "shares_held": h.shares_held,
            "trader_all_time_pnl": h.trader_all_time_pnl,
            "pnl_display": h.pnl_display,
            "source": h.source,
            "username": h.username,
            "wallet_address": h.wallet_address,
        }
        for h in holders
    ]


def save_outputs(
    holders: List[Dict[str, Any]],
    event_id: str,
    output_dir: str = "."
) -> tuple[str, str]:
    """
    Save holders data to CSV and JSON files in an event-specific folder.

    Args:
        holders: List of holder dictionaries
        event_id: Event identifier for folder and filename
        output_dir: Base output directory path

    Returns:
        Tuple of (csv_path, json_path)
    """
    import os

    # Create event-specific subdirectory
    event_dir = os.path.join(output_dir, event_id)
    os.makedirs(event_dir, exist_ok=True)

    csv_path = os.path.join(event_dir, "holders.csv")
    json_path = os.path.join(event_dir, "holders.json")

    # Save CSV
    if holders:
        fieldnames = [
            "outcome",
            "holder",
            "shares_held",
            "trader_all_time_pnl",
            "pnl_display",
            "source",
            "username",
            "wallet_address",
        ]

        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(holders)

    # Save JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(holders, f, indent=2, ensure_ascii=False)

    return csv_path, json_path


def main():
    """Main entry point for the pipeline."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Fetch Polymarket event holder data for content creation"
    )
    parser.add_argument(
        "event_url",
        nargs="?",
        help="Polymarket event URL (e.g., https://polymarket.com/event/will-bitcoin-reach-100k)"
    )
    parser.add_argument(
        "--top", "-n",
        type=int,
        default=10,
        help="Number of top holders per outcome (default: 10)"
    )
    parser.add_argument(
        "--output", "-o",
        default=".",
        help="Output directory (default: current directory)"
    )
    parser.add_argument(
        "--display", "-d",
        action="store_true",
        help="Display results as formatted tables in terminal"
    )
    parser.add_argument(
        "--html",
        nargs="?",
        const="minimal",
        choices=["minimal", "dark", "interactive", "dashboard"],
        help="Export results as HTML file. Options: minimal (default), dark, interactive, dashboard"
    )
    parser.add_argument(
        "--charts",
        action="store_true",
        help="Generate visualization charts (PNG files)"
    )
    parser.add_argument(
        "--theme",
        nargs="?",
        const="list",
        help="Color theme for output (neon, minimal, light, high-contrast). Use --theme to list available"
    )

    args = parser.parse_args()

    # Handle theme listing (can be done without event_url)
    if args.theme:
        if args.theme == "list":
            if HAS_THEMES:
                print(list_themes())
                return 0
            else:
                safe_print("Theme system not available")
                return 1

        # Load the selected theme
        if HAS_THEMES:
            load_theme(args.theme)
            current_theme = get_current_theme()
            safe_print(f"Using theme: {current_theme.get('name', args.theme)}")

            # Apply theme colors to terminal display
            if HAS_DISPLAY:
                terminal_colors = get_terminal_colors()
                set_terminal_colors(terminal_colors)

    # Check if event_url is provided
    if not args.event_url:
        parser.error("event_url is required (unless using --theme list)")
        return 1

    safe_print(f"Fetching data for: {args.event_url}")

    try:
        # Step 1: Fetch event metadata
        safe_print("Fetching market metadata...")
        event_data = fetch_event_data(args.event_url)
        safe_print(f"   Found: {event_data['question']}")
        safe_print(f"   Condition ID: {event_data['condition_id']}")

        # Step 2: Get holders (fetch 50% more to account for filtering invalid holders)
        fetch_count = int(args.top * 1.5)
        safe_print(f"Fetching top {args.top} holders per outcome (fetching {fetch_count} with buffer for filtering)...")
        holders = get_outcome_holders(event_data["condition_id"], fetch_count)

        # Count by outcome
        yes_count = sum(1 for h in holders if h.outcome == "YES")
        no_count = sum(1 for h in holders if h.outcome == "NO")
        safe_print(f"   Found: {yes_count} YES holders, {no_count} NO holders")

        # Step 3: Enrich with PnL (placeholder)
        safe_print("Enriching with PnL data...")
        holders = enrich_with_pnl(holders, args.top)
        # PnL enrichment is now implemented - status will be shown in enrich_with_pnl

        # Step 4: Format for export
        formatted = format_for_content(holders)

        # Step 5: Save outputs
        safe_print("Saving outputs...")
        event_dir = os.path.join(args.output, event_data["slug"])
        csv_path, json_path = save_outputs(
            formatted,
            event_data["slug"],
            args.output
        )

        safe_print(f"\nDone!")
        safe_print(f"   Event folder: {event_dir}/")
        safe_print(f"   CSV: {csv_path}")
        safe_print(f"   JSON: {json_path}")

        # Step 6: Generate charts if requested (do this before HTML so charts can be embedded)
        charts = {}
        if args.charts and HAS_CHARTS:
            charts_dir = os.path.join(event_dir, "charts")
            charts = generate_all_charts(
                formatted,
                event_data.get('question', 'Polymarket Event'),
                output_dir=charts_dir,
                event_slug=event_data['slug']
            )
            safe_print(f"   Charts: {len(charts)} files in {charts_dir}/")
        elif args.charts and not HAS_CHARTS:
            safe_print("   Note: Chart generation not available (install matplotlib)")

        # Step 7: Export HTML if requested (with embedded charts if available)
        if args.html and HAS_HTML:
            html_path = os.path.join(event_dir, "holders.html")
            he(
                formatted,
                event_data.get('question', 'Polymarket Event'),
                event_url=args.event_url,
                output_path=html_path,
                template=args.html,
                charts=charts if charts else None
            )
            if charts:
                safe_print(f"   HTML: {html_path} (with {len(charts)} embedded charts)")
            else:
                safe_print(f"   HTML: {html_path}")
        elif args.html and not HAS_HTML:
            safe_print("   Note: HTML export not available")

        # Print summary
        safe_print(f"\nSummary:")
        safe_print(f"   Total holders: {len(formatted)}")
        safe_print(f"   YES outcome: {yes_count} holders")
        safe_print(f"   NO outcome: {no_count} holders")

        # Display formatted tables if requested
        if args.display and HAS_DISPLAY:
            # Display event banner first
            display_event_banner(event_data.get('question', ''), args.event_url)
            # Then display the tables
            display_holders_table(holders, f"Top {args.top} Holders per Outcome")
            display_summary_stats(holders)
            display_insights(holders, event_data.get('question', ''))
        elif args.display and not HAS_DISPLAY:
            safe_print("\nNote: Install tabulate for pretty tables: pip install tabulate")

    except Exception as e:
        safe_print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
