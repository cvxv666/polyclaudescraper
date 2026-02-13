#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Display Utilities - Cyber/Neon Edition
=====================================
Vibrant neon-colored terminal tables using Rich library.
Now with theme support!
"""

import sys
import os

# Set UTF-8 encoding for Windows console
if sys.platform == "win32":
    os.system("")
    # Set console output to UTF-8 mode
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, 'strict')

from typing import List, Optional, Dict
from rich.console import Console
from rich.table import Table as RichTable
from rich.text import Text
from rich.panel import Panel
from rich import box


# Default Cyber/Neon color palette
DEFAULT_COLORS = {
    "yes_color": "#00ffff",
    "no_color": "#ff00ff",
    "positive_pnl": "#00ff00",
    "negative_pnl": "#ff3366",
    "neutral_pnl": "#ffffff",
    "title_color": "#ffff00",
    "insight_color": "#ff9900",
    "question_color": "#00ccff",
}

# Current color palette (can be updated by theme system)
_current_colors = DEFAULT_COLORS.copy()


def set_terminal_colors(colors: Dict[str, str]) -> None:
    """Update the terminal color palette from a theme."""
    global _current_colors
    _current_colors.update(colors)


def get_terminal_colors() -> Dict[str, str]:
    """Get the current terminal color palette."""
    return _current_colors


# Convenience accessors
def YES_COLOR() -> str: return _current_colors.get("yes_color", "#00ffff")
def NO_COLOR() -> str: return _current_colors.get("no_color", "#ff00ff")
def POSITIVE_PNL() -> str: return _current_colors.get("positive_pnl", "#00ff00")
def NEGATIVE_PNL() -> str: return _current_colors.get("negative_pnl", "#ff3366")
def NEUTRAL_PNL() -> str: return _current_colors.get("neutral_pnl", "#ffffff")
def TITLE_COLOR() -> str: return _current_colors.get("title_color", "#ffff00")
def INSIGHT_COLOR() -> str: return _current_colors.get("insight_color", "#ff9900")
def QUESTION_COLOR() -> str: return _current_colors.get("question_color", "#00ccff")


# Configure Console for Windows with better color support
console = Console(
    force_terminal=True,
    legacy_windows=False,
    width=None
)


def safe_print(msg: str) -> None:
    """Print with encoding fallback for Windows."""
    try:
        print(msg)
    except UnicodeEncodeError:
        msg = msg.encode('cp1251', errors='replace').decode('cp1251')
        print(msg)


def format_number(num: float, suffix: str = "") -> str:
    """Format number with thousands separator."""
    if abs(num) >= 1_000_000:
        return f"{num/1_000_000:.1f}M{suffix}"
    elif abs(num) >= 1_000:
        return f"{num/1_000:.0f}K{suffix}"
    else:
        return f"{num:.0f}{suffix}"


def pnl_color(pnl_value: Optional[float]) -> str:
    """Return color based on PnL value."""
    if pnl_value is None:
        return "dim"
    elif pnl_value > 0:
        return POSITIVE_PNL()
    elif pnl_value < 0:
        return NEGATIVE_PNL()
    else:
        return NEUTRAL_PNL()


def format_pnl_colored(pnl: Optional[float], pnl_display: str) -> Text:
    """Format PnL with appropriate neon colors."""
    text = Text(pnl_display)
    if pnl is None:
        text.stylize("dim")
    elif pnl > 0:
        text.stylize(f"bold {POSITIVE_PNL()}")
    elif pnl < 0:
        text.stylize(f"bold {NEGATIVE_PNL()}")
    else:
        text.stylize(NEUTRAL_PNL())
    return text


def display_event_banner(event_name: str, event_url: str = ""):
    """
    Display a stylish banner with the event name at the top.

    Args:
        event_name: The market question/event title
        event_url: Optional event URL (not displayed, kept for compatibility)
    """
    # Create main title with neon styling
    title_text = Text(event_name, style=f"bold {QUESTION_COLOR()}")

    # Create the panel with gradient border effect
    panel = Panel(
        title_text,
        title="📊 ",
        title_align="left",
        border_style=QUESTION_COLOR(),
        padding=(1, 2),
        expand=True
    )

    console.print()
    console.print(panel)
    console.print()


def display_holders_table(holders, title: str = "Top Holders", max_rows: int = 20):
    """
    Display holders as vibrant neon tables, separated by outcome.

    Args:
        holders: List of Holder objects or dictionaries
        title: Table title
        max_rows: Maximum rows to display per outcome
    """
    if not holders:
        safe_print("[dim]No holders to display.[/dim]")
        return

    # Separate by outcome
    yes_holders = []
    no_holders = []

    # Convert to list of dicts and separate
    for h in holders[:max_rows * 2]:
        if hasattr(h, 'outcome'):
            outcome = h.outcome
            holder = h.holder
            shares = h.shares_held
            pnl = h.trader_all_time_pnl
            pnl_disp = h.pnl_display
            username = f"@{h.username}" if h.username else "—"
        else:
            outcome = h.get("outcome")
            holder = h.get("holder")
            shares = h.get("shares_held", 0)
            pnl = h.get("trader_all_time_pnl")
            pnl_disp = h.get("pnl_display", "N/A")
            username = f"@{h.get('username')}" if h.get("username") else "—"

        if outcome == "YES":
            yes_holders.append((holder, shares, pnl, pnl_disp, username))
        elif outcome == "NO":
            no_holders.append((holder, shares, pnl, pnl_disp, username))

    # Display both tables with a gap
    if yes_holders:
        _display_outcome_table(yes_holders, "YES", title, YES_COLOR())
        console.print()  # Blank line between tables

    if no_holders:
        _display_outcome_table(no_holders, "NO", title, NO_COLOR())


def _display_outcome_table(holders_data, outcome: str, main_title: str, accent_color: str):
    """Display a single outcome table with neon styling."""
    if not holders_data:
        return

    # Create the table with cyber styling
    table = RichTable(
        title=Text(main_title, style=f"bold {TITLE_COLOR()}"),
        show_header=True,
        header_style=f"bold {accent_color}",
        border_style=accent_color,
        box=box.DOUBLE_EDGE,
        pad_edge=True,
        padding=(0, 1)
    )

    # Add columns with colored headers
    table.add_column(
        Text("👤 Holder", style=accent_color),
        style=f"dim cyan",
        width=20
    )
    table.add_column(
        Text("📊 Shares", style=accent_color),
        justify="right",
        style="white",
        width=12
    )
    table.add_column(
        Text("💰 PnL", style=accent_color),
        justify="right",
        width=12
    )
    table.add_column(
        Text("🏷️ Username", style=accent_color),
        style=f"dim {accent_color}",
        width=18
    )

    # Calculate totals
    total_shares = sum(h[1] for h in holders_data)
    total_pnl = sum(h[2] for h in holders_data if h[2] is not None)

    # Add rows
    for holder, shares, pnl, pnl_disp, username in holders_data:
        pnl_text = format_pnl_colored(pnl, pnl_disp)
        table.add_row(holder, f"{shares:,}", pnl_text, username)

    # Add separator row
    table.add_row(*["—" * 12] * 4)

    # Add total row with neon styling
    total_pnl_display = format_pnl_float(total_pnl) if total_pnl else "N/A"
    total_pnl_text = Text(total_pnl_display)
    if total_pnl and total_pnl > 0:
        total_pnl_text.stylize(f"bold {POSITIVE_PNL()}")
    elif total_pnl and total_pnl < 0:
        total_pnl_text.stylize(f"bold {NEGATIVE_PNL()}")

    table.add_row(
        Text("⚡ TOTAL", style=f"bold {TITLE_COLOR()}"),
        Text(f"{total_shares:,}", style=f"bold {TITLE_COLOR()}"),
        total_pnl_text,
        Text("—", style="dim")
    )

    # Wrap in a panel with outcome indicator
    outcome_emoji = "🟢" if outcome == "YES" else "🔴"
    outcome_color = YES_COLOR() if outcome == "YES" else NO_COLOR()

    panel = Panel(
        table,
        title=f"{outcome_emoji} {outcome} OUTCOME",
        title_align="left",
        border_style=accent_color,
        padding=(0, 1)
    )

    console.print(panel)


def display_summary_stats(holders):
    """Display summary statistics with neon styling."""
    if not holders:
        return

    yes_holders = [h for h in holders if (h.outcome if hasattr(h, 'outcome') else h.get("outcome")) == "YES"]
    no_holders = [h for h in holders if (h.outcome if hasattr(h, 'outcome') else h.get("outcome")) == "NO"]

    yes_shares = sum(h.shares_held if hasattr(h, 'shares_held') else h.get("shares_held", 0) for h in yes_holders)
    no_shares = sum(h.shares_held if hasattr(h, 'shares_held') else h.get("shares_held", 0) for h in no_holders)

    top_yes = max(yes_holders, key=lambda h: h.shares_held if hasattr(h, 'shares_held') else h.get("shares_held", 0), default=None)
    top_no = max(no_holders, key=lambda h: h.shares_held if hasattr(h, 'shares_held') else h.get("shares_held", 0), default=None)

    console.print()
    console.print(Rule(Text("📊 SUMMARY STATISTICS", style=f"bold {TITLE_COLOR()}"), style=YES_COLOR()))
    console.print()

    # Create stats table
    table = RichTable(
        show_header=False,
        border_style=YES_COLOR(),
        box=box.ROUNDED,
        pad_edge=True
    )

    table.add_column("Metric", style="cyan", width=25)
    table.add_column("Value", style="white")

    table.add_row(
        Text("📋 Total Holders", style="cyan"),
        Text(f"{len(holders)}", style=f"bold {TITLE_COLOR()}")
    )
    table.add_row(
        Text("🟢 YES Holders", style=YES_COLOR()),
        Text(f"{len(yes_holders)}", style=YES_COLOR())
    )
    table.add_row(
        Text("🔴 NO Holders", style=NO_COLOR()),
        Text(f"{len(no_holders)}", style=NO_COLOR())
    )
    table.add_row(
        Text("✅ YES Shares", style=YES_COLOR()),
        Text(f"{yes_shares:,}", style=f"bold {YES_COLOR()}")
    )
    table.add_row(
        Text("❌ NO Shares", style=NO_COLOR()),
        Text(f"{no_shares:,}", style=f"bold {NO_COLOR()}")
    )

    if top_yes:
        username_yes = f"@{top_yes.username}" if (hasattr(top_yes, 'username') and top_yes.username) else top_yes.holder if hasattr(top_yes, 'holder') else "—"
        pnl_yes = top_yes.pnl_display if hasattr(top_yes, 'pnl_display') else "N/A"
        pnl_color = POSITIVE_PNL() if top_yes.trader_all_time_pnl and top_yes.trader_all_time_pnl > 0 else (NEGATIVE_PNL() if top_yes.trader_all_time_pnl and top_yes.trader_all_time_pnl < 0 else NEUTRAL_PNL())

        table.add_row(
            Text("👑 Top YES Holder", style=YES_COLOR()),
            Text(username_yes, style=f"bold {YES_COLOR()}")
        )
        table.add_row(
            Text("📈 Top YES Position", style="cyan"),
            Text(f"{top_yes.shares_held if hasattr(top_yes, 'shares_held') else 0:,} shares", style="white")
        )
        table.add_row(
            Text("💵 Top YES PnL", style="cyan"),
            Text(pnl_yes, style=f"bold {pnl_color}")
        )

    if top_no:
        username_no = f"@{top_no.username}" if (hasattr(top_no, 'username') and top_no.username) else top_no.holder if hasattr(top_no, 'holder') else "—"
        pnl_no = top_no.pnl_display if hasattr(top_no, 'pnl_display') else "N/A"
        pnl_color = POSITIVE_PNL() if top_no.trader_all_time_pnl and top_no.trader_all_time_pnl > 0 else (NEGATIVE_PNL() if top_no.trader_all_time_pnl and top_no.trader_all_time_pnl < 0 else NEUTRAL_PNL())

        table.add_row(
            Text("👑 Top NO Holder", style=NO_COLOR()),
            Text(username_no, style=f"bold {NO_COLOR()}")
        )
        table.add_row(
            Text("📉 Top NO Position", style="cyan"),
            Text(f"{top_no.shares_held if hasattr(top_no, 'shares_held') else 0:,} shares", style="white")
        )
        table.add_row(
            Text("💵 Top NO PnL", style="cyan"),
            Text(pnl_no, style=f"bold {pnl_color}")
        )

    console.print(table)


def display_insights(holders, question: str = ""):
    """Display key insights with neon styling."""
    if not holders:
        return

    console.print()
    console.print(Rule(Text("💡 KEY INSIGHTS", style=f"bold {TITLE_COLOR()}"), style=INSIGHT_COLOR()))
    console.print()

    if question:
        console.print(Text(f"🎯 Market: ", style="dim cyan"), Text(question, style=f"bold {QUESTION_COLOR()}"))
        console.print()

    # Find most profitable traders
    profitable = [
        h for h in holders
        if (h.trader_all_time_pnl if hasattr(h, 'trader_all_time_pnl') else h.get("trader_all_time_pnl")) is not None
        and (h.trader_all_time_pnl if hasattr(h, 'trader_all_time_pnl') else h.get("trader_all_time_pnl")) > 0
    ]

    if profitable:
        profitable.sort(
            key=lambda h: h.trader_all_time_pnl if hasattr(h, 'trader_all_time_pnl') else h.get("trader_all_time_pnl", 0),
            reverse=True
        )
        top_3 = profitable[:3]

        console.print(Text("🏆 Top Profitable Traders:", style=f"bold {POSITIVE_PNL()}"))
        for i, h in enumerate(top_3, 1):
            username = h.username if hasattr(h, 'username') else h.get("username")
            pnl = h.trader_all_time_pnl if hasattr(h, 'trader_all_time_pnl') else h.get("trader_all_time_pnl", 0)
            outcome = h.outcome if hasattr(h, 'outcome') else h.get("outcome")
            shares = h.shares_held if hasattr(h, 'shares_held') else h.get("shares_held", 0)
            name = f"@{username}" if username else h.holder if hasattr(h, 'holder') else h.get("holder")

            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉"
            console.print(f"  {medal} {Text(name, style=f'bold {POSITIVE_PNL()}')} - {Text(format_pnl_float(pnl), style=f'bold {POSITIVE_PNL()}')}, {Text(f'{shares:,} {outcome}', style='white')} shares")
        console.print()

    # Find largest positions
    sorted_by_shares = sorted(
        holders,
        key=lambda h: h.shares_held if hasattr(h, 'shares_held') else h.get("shares_held", 0),
        reverse=True
    )[:3]

    console.print(Text("📊 Largest Positions:", style=f"bold {INSIGHT_COLOR()}"))
    for i, h in enumerate(sorted_by_shares, 1):
        username = h.username if hasattr(h, 'username') else h.get("username")
        outcome = h.outcome if hasattr(h, 'outcome') else h.get("outcome")
        shares = h.shares_held if hasattr(h, 'shares_held') else h.get("shares_held", 0)
        pnl = h.pnl_display if hasattr(h, 'pnl_display') else h.get("pnl_display", "N/A")
        name = f"@{username}" if username else h.holder if hasattr(h, 'holder') else h.get("holder")

        color = YES_COLOR() if outcome == "YES" else NO_COLOR()
        console.print(f"  {i}. ", Text(name, style=f'bold {color}'), " - ", Text(f'{shares:,} {outcome}', style=f'bold {color}'), ", ", Text(f'PnL: {pnl}', style='white'))


def format_pnl_float(pnl: float) -> str:
    """Format PnL float for display."""
    if pnl >= 1_000_000:
        return f"+${pnl/1_000_000:.1f}M"
    elif pnl >= 1_000:
        return f"+${pnl/1_000:.0f}K"
    elif pnl > 0:
        return f"+${pnl:.0f}"
    elif pnl < 0:
        return f"-${abs(pnl):,.0f}"
    else:
        return "$0"


# Import Rule for separator lines
from rich.rule import Rule
