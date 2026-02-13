#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Theme Manager Module
====================
Load and apply custom color themes across all output formats.
"""

import os
import json
import sys
from typing import Dict, Any, Optional
from pathlib import Path

# Configure UTF-8 encoding for Windows console
if sys.platform == "win32":
    os.system("")
    import codecs
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, 'strict')
    if hasattr(sys.stderr, 'buffer'):
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, 'strict')


# Default theme directory
THEMES_DIR = Path(__file__).parent / "themes"


# Default neon theme (built-in fallback)
DEFAULT_THEME = {
    "name": "Neon Cyberpunk",
    "id": "neon",
    "description": "Vibrant cyberpunk aesthetic with high-contrast neon colors",
    "terminal": {
        "yes_color": "#00ffff",
        "no_color": "#ff00ff",
        "positive_pnl": "#00ff00",
        "negative_pnl": "#ff3366",
        "neutral_pnl": "#ffffff",
        "title_color": "#ffff00",
        "insight_color": "#ff9900",
        "question_color": "#00ccff",
        "border_style": "double"
    },
    "html": {
        "background": "#0f1419",
        "foreground": "#e6edf3",
        "card_background": "#161b22",
        "border": "#30363d",
        "yes_color": "#3fb950",
        "no_color": "#f85149",
        "positive_pnl": "#3fb950",
        "negative_pnl": "#f85149",
        "header_gradient_start": "#238636",
        "header_gradient_end": "#1f6feb",
        "accent": "#58a6ff"
    },
    "charts": {
        "background": "#0f1419",
        "foreground": "#e6edf3",
        "yes_color": "#00ffff",
        "no_color": "#ff00ff",
        "positive_pnl": "#00ff00",
        "negative_pnl": "#ff3366",
        "grid_color": "#21262d",
        "title_color": "#ffff00"
    }
}


class ThemeManager:
    """Manages loading and applying color themes."""

    def __init__(self, themes_dir: Optional[Path] = None):
        """
        Initialize the theme manager.

        Args:
            themes_dir: Directory containing theme JSON files
        """
        self.themes_dir = themes_dir or THEMES_DIR
        self._current_theme = None
        self._available_themes = {}

    def list_available_themes(self) -> Dict[str, Dict[str, str]]:
        """
        Scan themes directory and return available themes.

        Returns:
            Dict mapping theme_id to theme metadata
        """
        if not self._available_themes:
            for theme_file in self.themes_dir.glob("*.json"):
                try:
                    with open(theme_file, 'r', encoding='utf-8') as f:
                        theme = json.load(f)
                        theme_id = theme.get('id', theme_file.stem)
                        self._available_themes[theme_id] = {
                            'name': theme.get('name', theme_id.title()),
                            'description': theme.get('description', ''),
                            'file': str(theme_file)
                        }
                except Exception as e:
                    print(f"Warning: Could not load theme {theme_file}: {e}")

        return self._available_themes

    def load_theme(self, theme_id: str) -> Dict[str, Any]:
        """
        Load a theme by ID.

        Args:
            theme_id: Theme identifier (e.g., 'neon', 'minimal', 'light')

        Returns:
            Theme configuration dictionary
        """
        # Check for built-in default
        if theme_id == "neon":
            self._current_theme = DEFAULT_THEME
            return self._current_theme

        # Try to load from file
        theme_file = self.themes_dir / f"{theme_id}.json"

        if theme_file.exists():
            try:
                with open(theme_file, 'r', encoding='utf-8') as f:
                    self._current_theme = json.load(f)
                return self._current_theme
            except Exception as e:
                print(f"Warning: Error loading theme {theme_id}: {e}")
                print(f"Using default theme instead.")
                return DEFAULT_THEME
        else:
            print(f"Warning: Theme '{theme_id}' not found at {theme_file}")
            print(f"Available themes: {', '.join(self.list_available_themes().keys())}")
            print(f"Using default theme instead.")
            return DEFAULT_THEME

    def get_current_theme(self) -> Dict[str, Any]:
        """
        Get the currently loaded theme.

        Returns:
            Theme configuration dictionary (defaults to neon if none loaded)
        """
        if self._current_theme is None:
            return DEFAULT_THEME
        return self._current_theme

    def get_terminal_colors(self) -> Dict[str, str]:
        """Get terminal color palette from current theme."""
        return self.get_current_theme().get('terminal', {})

    def get_html_colors(self) -> Dict[str, str]:
        """Get HTML color palette from current theme."""
        return self.get_current_theme().get('html', {})

    def get_chart_colors(self) -> Dict[str, str]:
        """Get chart color palette from current theme."""
        return self.get_current_theme().get('charts', {})

    def format_theme_list(self) -> str:
        """
        Format a list of available themes for display.

        Returns:
            Formatted string listing all themes
        """
        themes = self.list_available_themes()
        lines = []
        lines.append("Available Themes:")
        lines.append("=" * 50)

        for theme_id, metadata in themes.items():
            lines.append(f"\n{theme_id}")
            lines.append(f"  Name: {metadata['name']}")
            lines.append(f"  {metadata['description']}")

        return "\n".join(lines)


# Global theme manager instance
_theme_manager = ThemeManager()


def get_theme_manager() -> ThemeManager:
    """Get the global theme manager instance."""
    return _theme_manager


def load_theme(theme_id: str) -> Dict[str, Any]:
    """
    Load a theme by ID using the global theme manager.

    Args:
        theme_id: Theme identifier

    Returns:
        Theme configuration dictionary
    """
    return _theme_manager.load_theme(theme_id)


def get_current_theme() -> Dict[str, Any]:
    """Get the currently loaded theme."""
    return _theme_manager.get_current_theme()


def list_themes() -> str:
    """List all available themes."""
    return _theme_manager.format_theme_list()


def get_terminal_colors() -> Dict[str, str]:
    """Get terminal color palette."""
    return _theme_manager.get_terminal_colors()


def get_html_colors() -> Dict[str, str]:
    """Get HTML color palette."""
    return _theme_manager.get_html_colors()


def get_chart_colors() -> Dict[str, str]:
    """Get chart color palette."""
    return _theme_manager.get_chart_colors()


if __name__ == "__main__":
    # Test theme loading
    print(list_themes())
    print("\n" + "=" * 50)
    print("\nTesting theme loading...")

    for theme_id in ['neon', 'minimal', 'light', 'high-contrast']:
        print(f"\nLoading theme: {theme_id}")
        theme = load_theme(theme_id)
        print(f"  Name: {theme.get('name')}")
        print(f"  YES color: {theme.get('terminal', {}).get('yes_color')}")
        print(f"  Positive PnL: {theme.get('html', {}).get('positive_pnl')}")
