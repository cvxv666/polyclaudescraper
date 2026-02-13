#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chart Generation Module
=======================
Generate themed visualization charts from Polymarket holder data.
"""

import os
import sys
import base64
import warnings
from typing import List, Dict, Any, Optional
from datetime import datetime

# Suppress all warnings
warnings.filterwarnings("ignore")

# Configure UTF-8 encoding for Windows console
if sys.platform == "win32":
    os.system("")
    import codecs
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, 'strict')
    if hasattr(sys.stderr, 'buffer'):
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, 'strict')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Better font configuration
matplotlib.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'sans-serif']
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['font.size'] = 11
matplotlib.rcParams['axes.linewidth'] = 1.2
matplotlib.rcParams['grid.linewidth'] = 0.8
matplotlib.rcParams['lines.linewidth'] = 2
matplotlib.rcParams['patch.linewidth'] = 0.8

import logging
logging.getLogger('matplotlib').setLevel(logging.ERROR)

# Get theme colors
try:
    from theme_manager import get_chart_colors
    HAS_THEMES = True
except ImportError:
    HAS_THEMES = False


def get_theme_colors() -> Dict[str, str]:
    """Get current theme colors for charts."""
    if HAS_THEMES:
        colors = get_chart_colors()
        if colors:
            return colors

    # Default neon colors
    return {
        'background': '#0f1419',
        'foreground': '#e6edf3',
        'yes_color': '#00ffff',
        'no_color': '#ff00ff',
        'positive_pnl': '#00ff00',
        'negative_pnl': '#ff3366',
        'grid_color': '#21262d',
        'title_color': '#ffff00',
    }


def safe_print(msg: str) -> None:
    """Print with encoding fallback for Windows."""
    try:
        print(msg)
    except UnicodeEncodeError:
        msg = msg.encode('cp1251', errors='replace').decode('cp1251')
        print(msg)


def format_pnl_short(pnl: Optional[float]) -> str:
    """Format PnL value concisely."""
    if pnl is None:
        return "N/A"
    abs_pnl = abs(pnl)
    if abs_pnl >= 1_000_000:
        return f"${pnl/1_000_000:.1f}M"
    elif abs_pnl >= 1_000:
        return f"${pnl/1_000:.0f}K"
    else:
        return f"${abs(pnl):.0f}"


def apply_theme_style(fig, ax):
    """Apply theme styling to figure and axes."""
    colors = get_theme_colors()

    # Set figure background
    fig.patch.set_facecolor(colors['background'])

    # Set axes background
    ax.set_facecolor(colors['background'])

    # Style axes
    ax.spines['bottom'].set_color('#30363d')
    ax.spines['top'].set_color('#30363d')
    ax.spines['left'].set_color('#30363d')
    ax.spines['right'].set_color('#30363d')

    # Tick colors
    ax.tick_params(axis='x', colors=colors['foreground'])
    ax.tick_params(axis='y', colors=colors['foreground'])

    # Grid
    ax.grid(True, color=colors['grid_color'], alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    # Label colors
    ax.xaxis.label.set_color(colors['foreground'])
    ax.yaxis.label.set_color(colors['foreground'])
    ax.title.set_color(colors['title_color'])

    return colors


def create_top_holders_bar_chart(
    holders: List[Dict[str, Any]],
    top_n: int = 10,
    event_name: str = ""
) -> plt.Figure:
    """Horizontal bar chart of top holders by position size."""
    sorted_holders = sorted(holders, key=lambda h: h.get('shares_held', 0), reverse=True)[:top_n]

    colors = get_theme_colors()
    fig, ax = plt.subplots(figsize=(14, 8), dpi=200)
    apply_theme_style(fig, ax)

    # Prepare data
    names = [f"@{h.get('username', h.get('holder', 'Anon'))}"[:20] for h in sorted_holders]
    shares = [h.get('shares_held', 0) for h in sorted_holders]
    outcomes = [h.get('outcome', '') for h in sorted_holders]

    # Color bars by outcome
    bar_colors = [colors['yes_color'] if o == 'YES' else colors['no_color'] for o in outcomes]

    # Create bars
    y_pos = np.arange(len(names))
    bars = ax.barh(y_pos, shares, color=bar_colors, alpha=0.85, edgecolor='white', linewidth=1)

    # Customize
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=10, color=colors['foreground'])
    ax.invert_yaxis()
    ax.set_xlabel('Shares Held', fontsize=12, color=colors['foreground'], fontweight='bold')
    ax.set_title(f'Top {top_n} Holders by Position Size', fontsize=14, fontweight='bold',
                  color=colors['title_color'], pad=15)

    # Add value labels
    max_shares = max(shares) if shares else 1
    for bar, share in zip(bars, shares):
        label = f"{share:,}"
        ax.text(bar.get_width() + max_shares * 0.01, bar.get_y() + bar.get_height()/2,
                label, va='center', fontsize=9, color=colors['foreground'], fontweight='bold')

    # Legend
    yes_patch = mpatches.Patch(color=colors['yes_color'], label='YES', alpha=0.85)
    no_patch = mpatches.Patch(color=colors['no_color'], label='NO', alpha=0.85)
    ax.legend(handles=[yes_patch, no_patch], loc='lower right', frameon=True,
               facecolor=colors['background'], edgecolor='#30363d', labelcolor=colors['foreground'])

    plt.tight_layout()
    return fig


def create_outcome_distribution_pie_chart(
    holders: List[Dict[str, Any]],
    event_name: str = ""
) -> plt.Figure:
    """Dual pie charts: by holder count and by total shares."""
    colors = get_theme_colors()

    yes_holders = [h for h in holders if h.get('outcome') == 'YES']
    no_holders = [h for h in holders if h.get('outcome') == 'NO']

    yes_count = len(yes_holders)
    no_count = len(no_holders)
    yes_shares = sum(h.get('shares_held', 0) for h in yes_holders)
    no_shares = sum(h.get('shares_held', 0) for h in no_holders)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), dpi=200)

    # Apply theme to both axes
    apply_theme_style(fig, ax1)
    apply_theme_style(fig, ax2)

    pie_colors = [colors['yes_color'], colors['no_color']]
    explode = (0.05, 0.05)

    # Pie 1: By holder count
    sizes1 = [yes_count, no_count]
    wedges1, texts1, autotexts1 = ax1.pie(
        sizes1, explode=explode, colors=pie_colors,
        autopct='%1.1f%%', startangle=90,
        textprops={'fontsize': 12, 'color': colors['foreground'], 'fontweight': 'bold'}
    )
    ax1.set_title('By Holder Count', fontsize=13, fontweight='bold', color=colors['title_color'], pad=15)

    # Pie 2: By shares
    sizes2 = [yes_shares, no_shares]
    wedges2, texts2, autotexts2 = ax2.pie(
        sizes2, explode=explode, colors=pie_colors,
        autopct='%1.1f%%', startangle=90,
        textprops={'fontsize': 12, 'color': colors['foreground'], 'fontweight': 'bold'}
    )
    ax2.set_title('By Total Shares', fontsize=13, fontweight='bold', color=colors['title_color'], pad=15)

    # Global title
    fig.suptitle('YES vs NO Distribution', fontsize=15, fontweight='bold',
                 color=colors['title_color'], y=0.98)

    plt.tight_layout()
    return fig


def create_pnl_distribution_scatter(
    holders: List[Dict[str, Any]],
    event_name: str = ""
) -> plt.Figure:
    """Scatter plot: position size vs PnL."""
    colors = get_theme_colors()

    # Filter holders with PnL
    holders_with_pnl = [h for h in holders if h.get('trader_all_time_pnl') is not None]

    if not holders_with_pnl:
        fig, ax = plt.subplots(figsize=(14, 8), dpi=200)
        apply_theme_style(fig, ax)
        ax.text(0.5, 0.5, 'No PnL Data Available', ha='center', va='center',
                fontsize=14, color=colors['foreground'], fontweight='bold')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title('Position Size vs Trader PnL', fontsize=14, fontweight='bold', color=colors['title_color'])
        for spine in ax.spines.values():
            spine.set_visible(False)
        return fig

    fig, ax = plt.subplots(figsize=(14, 8), dpi=200)
    apply_theme_style(fig, ax)

    yes_data = [(h.get('shares_held', 0), h.get('trader_all_time_pnl', 0),
                  h.get('username', h.get('holder', 'Anon')))
                 for h in holders_with_pnl if h.get('outcome') == 'YES']
    no_data = [(h.get('shares_held', 0), h.get('trader_all_time_pnl', 0),
                 h.get('username', h.get('holder', 'Anon')))
                for h in holders_with_pnl if h.get('outcome') == 'NO']

    # Plot
    if yes_data:
        yes_shares, yes_pnl, yes_names = zip(*yes_data)
        ax.scatter(yes_shares, yes_pnl, c=colors['yes_color'], s=120, alpha=0.8,
                   edgecolors='white', linewidth=1.5, label='YES', zorder=3)

    if no_data:
        no_shares, no_pnl, no_names = zip(*no_data)
        ax.scatter(no_shares, no_pnl, c=colors['no_color'], s=120, alpha=0.8,
                   edgecolors='white', linewidth=1.5, label='NO', zorder=3)

    # Add zero line
    ax.axhline(y=0, color=colors['negative_pnl'], linestyle='--', alpha=0.7, linewidth=2, zorder=1)

    # Labels for top holders
    all_data = yes_data + no_data
    all_data.sort(key=lambda x: x[0], reverse=True)
    for shares, pnl, name in all_data[:5]:
        ax.annotate(f"@{name[:10]}" if len(name) < 12 else f"@{name[:9]}...",
                   (shares, pnl), xytext=(6, 6), textcoords='offset points',
                   fontsize=8, color=colors['foreground'], alpha=0.9,
                   bbox=dict(boxstyle='round,pad=0.3', facecolor=colors['background'],
                             edgecolor='#30363d', alpha=0.8))

    ax.set_xlabel('Position Size (Shares)', fontsize=12, color=colors['foreground'], fontweight='bold')
    ax.set_ylabel('Trader All-Time PnL (USD)', fontsize=12, color=colors['foreground'], fontweight='bold')
    ax.set_title('Position Size vs Trader PnL', fontsize=14, fontweight='bold', color=colors['title_color'], pad=15)

    ax.legend(loc='best', frameon=True, facecolor=colors['background'],
               edgecolor='#30363d', labelcolor=colors['foreground'])

    plt.tight_layout()
    return fig


def create_top_pnl_bar_chart(
    holders: List[Dict[str, Any]],
    top_n: int = 10,
    event_name: str = ""
) -> plt.Figure:
    """Horizontal bar chart of top traders by PnL."""
    colors = get_theme_colors()

    # Filter and sort by PnL
    holders_with_pnl = [(h, h.get('trader_all_time_pnl', 0))
                         for h in holders if h.get('trader_all_time_pnl') is not None]
    sorted_by_pnl = sorted(holders_with_pnl, key=lambda x: abs(x[1]), reverse=True)[:top_n]

    if not sorted_by_pnl:
        fig, ax = plt.subplots(figsize=(14, 8), dpi=200)
        apply_theme_style(fig, ax)
        ax.text(0.5, 0.5, 'No PnL Data Available', ha='center', va='center',
                fontsize=14, color=colors['foreground'], fontweight='bold')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f'Top {top_n} Traders by PnL', fontsize=14, fontweight='bold', color=colors['title_color'])
        for spine in ax.spines.values():
            spine.set_visible(False)
        return fig

    fig, ax = plt.subplots(figsize=(14, 8), dpi=200)
    apply_theme_style(fig, ax)

    names = []
    pnl_values = []
    bar_colors = []

    for h, pnl in sorted_by_pnl:
        name = h.get('username', h.get('holder', 'Anon'))
        names.append(f"@{name}"[:15] if name and name[0] != '0' else h.get('holder', 'Anon')[:15])
        pnl_values.append(pnl)
        bar_colors.append(colors['positive_pnl'] if pnl > 0 else colors['negative_pnl'])

    # Create bars
    y_pos = np.arange(len(names))
    bars = ax.barh(y_pos, pnl_values, color=bar_colors, alpha=0.85, edgecolor='white', linewidth=1)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=10, color=colors['foreground'])
    ax.invert_yaxis()
    ax.set_xlabel('All-Time PnL (USD)', fontsize=12, color=colors['foreground'], fontweight='bold')
    ax.set_title(f'Top {top_n} Traders by All-Time PnL', fontsize=14, fontweight='bold',
                  color=colors['title_color'], pad=15)

    # Value labels
    max_pnl = max(abs(p) for p in pnl_values) if pnl_values else 1
    for bar, pnl in zip(bars, pnl_values):
        label = format_pnl_short(pnl)
        x_pos = bar.get_width() + (max_pnl * 0.08 if pnl > 0 else max_pnl * 0.15)
        ax.text(x_pos, bar.get_y() + bar.get_height()/2,
                label, va='center', fontsize=9, color=colors['foreground'], fontweight='bold')

    # Zero line
    ax.axvline(x=0, color=colors['foreground'], linestyle='-', linewidth=1.5, alpha=0.5, zorder=1)

    # Legend
    profit_patch = mpatches.Patch(color=colors['positive_pnl'], label='Profit', alpha=0.85)
    loss_patch = mpatches.Patch(color=colors['negative_pnl'], label='Loss', alpha=0.85)
    ax.legend(handles=[profit_patch, loss_patch], loc='lower right', frameon=True,
               facecolor=colors['background'], edgecolor='#30363d', labelcolor=colors['foreground'])

    plt.tight_layout()
    return fig


def create_outcome_comparison_chart(
    holders: List[Dict[str, Any]],
    event_name: str = ""
) -> plt.Figure:
    """Side-by-side comparison of YES vs NO metrics."""
    colors = get_theme_colors()

    yes_holders = [h for h in holders if h.get('outcome') == 'YES']
    no_holders = [h for h in holders if h.get('outcome') == 'NO']

    yes_count = len(yes_holders)
    no_count = len(no_holders)
    yes_shares = sum(h.get('shares_held', 0) for h in yes_holders)
    no_shares = sum(h.get('shares_held', 0) for h in no_holders)

    # Use subplots_adjust to remove extra whitespace
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8), dpi=200)
    fig.subplots_adjust(left=0.08, right=0.96, top=0.90, bottom=0.12, wspace=0.25)
    apply_theme_style(fig, ax1)
    apply_theme_style(fig, ax2)

    # Chart 1: Holder counts
    x = ['YES', 'NO']
    counts = [yes_count, no_count]
    bar_colors1 = [colors['yes_color'], colors['no_color']]
    bars1 = ax1.bar(x, counts, color=bar_colors1, alpha=0.85, edgecolor='white', linewidth=1.5)

    ax1.set_ylabel('Number of Holders', fontsize=12, color=colors['foreground'], fontweight='bold')
    ax1.set_title('Holder Count', fontsize=14, fontweight='bold', color=colors['title_color'], pad=15)

    # Value labels on bars
    for bar, count in zip(bars1, counts):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(counts)*0.02,
                f'{count}', ha='center', va='bottom', fontsize=13, color=colors['foreground'], fontweight='bold')

    ax1.set_ylim(0, max(counts) * 1.15)

    # Chart 2: Shares comparison
    total_shares = [yes_shares, no_shares]
    avg_shares = [yes_shares/yes_count if yes_count > 0 else 0,
                  no_shares/no_count if no_count > 0 else 0]

    x2 = np.arange(len(x))
    width = 0.35

    bars2a = ax2.bar(x2 - width/2, total_shares, width, label='Total',
                     color=bar_colors1, alpha=0.85, edgecolor='white', linewidth=1.5)
    bars2b = ax2.bar(x2 + width/2, avg_shares, width, label='Avg per Holder',
                     color=[colors['foreground'], colors['foreground']], alpha=0.5, edgecolor='white', linewidth=1)

    ax2.set_ylabel('Shares', fontsize=12, color=colors['foreground'], fontweight='bold')
    ax2.set_title('Shares Comparison', fontsize=14, fontweight='bold', color=colors['title_color'], pad=15)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(x)

    # Value labels
    max_shares_val = max(total_shares) if total_shares else 1
    for bar, value in zip(bars2a, total_shares):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max_shares_val * 0.02,
                f'{value:,}', ha='center', va='bottom', fontsize=11, color=colors['foreground'], fontweight='bold')

    ax2.legend(loc='upper left', frameon=True, facecolor=colors['background'],
               edgecolor='#30363d', labelcolor=colors['foreground'], fontsize=11)

    # Global title at top
    fig.suptitle('Outcome Comparison Analysis', fontsize=16, fontweight='bold',
                 color=colors['title_color'], y=0.96)

    return fig


def create_pnl_bubble_comparison(
    holders: List[Dict[str, Any]],
    event_name: str = ""
) -> plt.Figure:
    """3D bubble map showing total PnL comparison between YES and NO holders as spheres."""
    from matplotlib.patches import Circle
    import math

    colors = get_theme_colors()

    # Calculate total PnL for each outcome
    yes_holders = [h for h in holders if h.get('outcome') == 'YES']
    no_holders = [h for h in holders if h.get('outcome') == 'NO']

    yes_pnl = sum(h.get('trader_all_time_pnl', 0) for h in yes_holders if h.get('trader_all_time_pnl') is not None)
    no_pnl = sum(h.get('trader_all_time_pnl', 0) for h in no_holders if h.get('trader_all_time_pnl') is not None)

    # Calculate sphere sizes using square root scale for proportional but reasonable differences
    # This prevents extreme size differences while maintaining proportionality
    max_pnl = max(abs(yes_pnl), abs(no_pnl)) if (yes_pnl or no_pnl) else 1

    # Size range: 1.2 to 3.2 (radius)
    min_radius = 1.2
    max_radius = 3.2

    # Use square root to soften the ratio while maintaining order
    yes_ratio = math.sqrt(abs(yes_pnl) / max_pnl) if max_pnl > 0 else 0.5
    no_ratio = math.sqrt(abs(no_pnl) / max_pnl) if max_pnl > 0 else 0.5

    yes_radius = min_radius + (max_radius - min_radius) * yes_ratio
    no_radius = min_radius + (max_radius - min_radius) * no_ratio

    # Position spheres using full width, ensuring no overlap
    # Start from edges and work inward
    padding = 0.5  # Gap from image edges
    gap = 0.8  # Minimum gap between spheres

    # Calculate available horizontal space
    total_radius = yes_radius + no_radius
    available_space = 10 - 2 * padding - gap

    # If spheres would overlap, scale them down proportionally
    if total_radius * 2 > available_space:
        scale = available_space / (total_radius * 2)
        yes_radius *= scale
        no_radius *= scale

    # Position YES on left, NO on right
    yes_center_x = padding + yes_radius
    no_center_x = 10 - padding - no_radius
    yes_center = (yes_center_x, 5)
    no_center = (no_center_x, 5)

    # Create figure
    fig, ax = plt.subplots(figsize=(16, 9), dpi=200)
    apply_theme_style(fig, ax)

    # Set up the plot area
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Helper function to create a 3D-looking sphere
    def create_sphere(center, radius, color):
        """Create a 3D-looking sphere with gradient shading."""
        x, y = center

        # Create gradient layers for 3D effect (from outer to inner)
        num_layers = 20
        for i in range(num_layers):
            layer_size = radius * (1 - i / num_layers)
            alpha = 0.15 + (i / num_layers) * 0.7

            # Highlight offset (top-left)
            offset = radius * 0.15

            circle = Circle((x - offset * (i / num_layers), y + offset * (i / num_layers)),
                          layer_size, color=color, alpha=alpha, zorder=2 + i)
            ax.add_patch(circle)

        # Main sphere body
        main_circle = Circle(center, radius, color=color, alpha=0.85, zorder=2 + num_layers)
        ax.add_patch(main_circle)

        # Highlight (shine) on top-left
        highlight = Circle((x - radius * 0.3, y + radius * 0.3), radius * 0.25,
                          color='white', alpha=0.15, zorder=2 + num_layers + 1)
        ax.add_patch(highlight)

        # Shadow on bottom-right
        shadow = Circle((x + radius * 0.1, y - radius * 0.1), radius * 0.4,
                       color=colors['background'], alpha=0.3, zorder=1)
        ax.add_patch(shadow)

    # Create the two spheres
    create_sphere(yes_center, yes_radius, colors['yes_color'])
    create_sphere(no_center, no_radius, colors['no_color'])

    # Scale font sizes based on sphere radius (but keep minimum for readability)
    def scale_font(base_size, radius):
        """Scale font based on sphere size, with minimum for readability."""
        return max(int(base_size * (radius / 2.2)), 14)

    # Labels inside spheres
    yes_font_size = scale_font(42, yes_radius)
    no_font_size = scale_font(42, no_radius)

    ax.text(yes_center[0], yes_center[1] + yes_radius * 0.15, 'YES', ha='center', va='center',
            fontsize=yes_font_size, color=colors['background'], fontweight='bold', zorder=100)
    ax.text(no_center[0], no_center[1] + no_radius * 0.15, 'NO', ha='center', va='center',
            fontsize=no_font_size, color=colors['background'], fontweight='bold', zorder=100)

    # PnL values (centered in sphere)
    yes_pnl_label = f"PnL ${yes_pnl/1_000_000:.1f}M" if abs(yes_pnl) >= 1_000_000 else f"PnL ${yes_pnl/1_000:.0f}K" if abs(yes_pnl) >= 1_000 else f"PnL ${yes_pnl:.0f}"
    no_pnl_label = f"PnL ${no_pnl/1_000_000:.1f}M" if abs(no_pnl) >= 1_000_000 else f"PnL ${no_pnl/1_000:.0f}K" if abs(no_pnl) >= 1_000 else f"PnL ${no_pnl:.0f}"

    yes_pnl_font = scale_font(24, yes_radius)
    no_pnl_font = scale_font(24, no_radius)

    ax.text(yes_center[0], yes_center[1] - yes_radius * 0.2, yes_pnl_label, ha='center', va='center',
            fontsize=yes_pnl_font, color=colors['background'], fontweight='bold', zorder=100)
    ax.text(no_center[0], no_center[1] - no_radius * 0.2, no_pnl_label, ha='center', va='center',
            fontsize=no_pnl_font, color=colors['background'], fontweight='bold', zorder=100)

    # Title
    ax.set_title('Total PnL Comparison by Outcome (Sphere Size ∝ Total PnL)',
                 fontsize=14, fontweight='bold', color=colors['title_color'], pad=15)

    plt.tight_layout()
    return fig


def generate_all_charts(
    holders: List[Dict[str, Any]],
    event_name: str,
    output_dir: str = ".",
    event_slug: str = "event"
) -> Dict[str, str]:
    """Generate all chart types and save as PNG files."""
    os.makedirs(output_dir, exist_ok=True)

    safe_print(f"🎨 Generating charts for: {event_name}")
    safe_print(f"   Output directory: {output_dir}")

    chart_functions = [
        ("top_holders_bar", create_top_holders_bar_chart, "top_holders.png"),
        ("outcome_pie", create_outcome_distribution_pie_chart, "outcome_pie.png"),
        ("pnl_scatter", create_pnl_distribution_scatter, "pnl_scatter.png"),
        ("top_pnl_bar", create_top_pnl_bar_chart, "top_pnl.png"),
        ("pnl_bubble", create_pnl_bubble_comparison, "pnl_bubble.png"),
    ]

    charts = {}

    for chart_name, chart_func, filename in chart_functions:
        try:
            safe_print(f"   Creating {chart_name}...")
            fig = chart_func(holders, event_name=event_name)

            filepath = os.path.join(output_dir, filename)
            fig.savefig(filepath, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
            plt.close(fig)

            # Convert to base64 for HTML embedding
            base64_data = get_chart_base64(filepath)
            if base64_data:
                charts[chart_name] = base64_data
                safe_print(f"     Saved: {filename} (base64 embedded)")
            else:
                safe_print(f"     Error: Could not convert {filename} to base64")

        except Exception as e:
            safe_print(f"     Error creating {chart_name}: {e}")

    safe_print(f"✓ Generated {len(charts)} charts")
    return charts


def get_chart_base64(filepath: str) -> Optional[str]:
    """Convert a chart PNG file to base64 string for HTML embedding."""
    try:
        with open(filepath, 'rb') as f:
            data = f.read()
            return base64.b64encode(data).decode('utf-8')
    except Exception as e:
        safe_print(f"       Error converting {filepath}: {e}")
        return None
