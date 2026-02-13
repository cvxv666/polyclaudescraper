#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Example usage of the Polymarket pipeline.

This demonstrates how to use the pipeline programmatically
or as a command-line tool.
"""

from polymarket_pipeline import (
    fetch_event_data,
    get_outcome_holders,
    enrich_with_pnl,
    format_for_content,
    save_outputs,
)

# Replace Unicode characters with ASCII alternatives for Windows console
def safe_print(s):
    """Print with ASCII fallback for Windows console."""
    replacements = {
        'Ⓜ️': '[MARKET]',
        '📊': '[DATA]',
        '💰': '[MONEY]',
        '💾': '[SAVE]',
        '✅': '[OK]',
        '❌': '[ERROR]',
        '📋': '[INFO]',
        '📱': '[PHONE]',
        '📈': '[UP]',
        '📉': '[DOWN]',
        '💡': '[BULB]',
        '🎯': '[TARGET]',
        '📄': '[FILE]',
        '1️⃣': '[1]',
        '2️⃣': '[2]',
        '3️⃣': '[3]',
        '4️⃣': '[4]',
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    print(s)


def example_programmatic_usage():
    """Example: Using the pipeline programmatically."""

    # Use a valid test event from the API
    # You can replace this with any Polymarket event URL
    event_url = "https://polymarket.com/event/will-joe-biden-get-coronavirus-before-the-election"

    safe_print("=" * 60)
    safe_print("Polymarket Pipeline Example")
    safe_print("=" * 60)

    # Step 1: Fetch event metadata
    safe_print("\n1️⃣  Fetching event metadata...")
    event_data = fetch_event_data(event_url)
    safe_print(f"   Question: {event_data['question']}")
    safe_print(f"   Condition ID: {event_data['condition_id']}")

    # Step 2: Get top holders
    safe_print("\n2️⃣  Fetching top holders...")
    holders = get_outcome_holders(event_data['condition_id'], top_n=5)

    # Display preview
    safe_print(f"\n   Top 3 holders:")
    for i, h in enumerate(holders[:3], 1):
        username = f" (@{h.username})" if h.username else ""
        safe_print(f"   {i}. {h.outcome}: {h.holder}{username} - {h.shares_held:,} shares")

    # Step 3: Enrich with PnL
    safe_print("\n3️⃣  Enriching with PnL...")
    holders = enrich_with_pnl(holders)

    # Step 4: Format and save
    safe_print("\n4️⃣  Formatting and saving...")
    formatted = format_for_content(holders)
    csv_path, json_path = save_outputs(formatted, event_data['slug'])

    safe_print(f"\n✅ Complete!")
    safe_print(f"   📄 CSV: {csv_path}")
    safe_print(f"   📋 JSON: {json_path}")

    # Generate X-ready content hooks
    safe_print("\n" + "=" * 60)
    safe_print("📱 X/Twitter Content Hooks")
    safe_print("=" * 60)

    # Find top holders by shares
    yes_holders = [h for h in holders if h.outcome == "YES"]
    no_holders = [h for h in holders if h.outcome == "NO"]

    if yes_holders:
        top_yes = yes_holders[0]
        username_yes = f"@{top_yes.username}" if top_yes.username else top_yes.holder
        safe_print(f"\n📈 Top YES Holder: {username_yes}")
        safe_print(f"   Position: {top_yes.shares_held:,} shares")

    if no_holders:
        top_no = no_holders[0]
        username_no = f"@{top_no.username}" if top_no.username else top_no.holder
        safe_print(f"\n📉 Top NO Holder: {username_no}")
        safe_print(f"   Position: {top_no.shares_held:,} shares")

    total_yes_shares = sum(h.shares_held for h in yes_holders)
    total_no_shares = sum(h.shares_held for h in no_holders)

    safe_print(f"\n💡 Insight:")
    safe_print(f"   Top 5 YES holders control: {total_yes_shares:,} shares")
    safe_print(f"   Top 5 NO holders control: {total_no_shares:,} shares")

    safe_print(f"\n🎯 Draft Tweet:")
    safe_print(f"   \"{event_data['question']}\"")
    safe_print(f"   ")
    safe_print(f"   Top YES whale: {username_yes} with {top_yes.shares_held:,} shares")
    safe_print(f"   Top NO whale: {username_no} with {top_no.shares_held:,} shares")
    safe_print(f"   ")
    safe_print(f"   Data: Polymarket holders")

    return formatted


if __name__ == "__main__":
    example_programmatic_usage()
