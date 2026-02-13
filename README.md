# Polymarket Data Pipeline

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Powerful data scraper for Polymarket prediction markets. Fetches top holders for YES/NO outcomes, enriches with trader PnL, and exports to CSV, JSON, HTML reports, and visualization charts.

**Perfect for:** Social media content creation, market analysis, and trader research.

## Features

- 📊 **Data Fetching** - Top holders for YES/NO outcomes from Polymarket API
- 💰 **PnL Enrichment** - Trader all-time profit/loss via profile scraping
- 🔗 **Clickable Profiles** - Direct links to Polymarket profiles in HTML exports
- 🎨 **4 Color Themes** - Customizable themes for terminal, HTML, and charts
- 📄 **4 HTML Templates** - Minimal, Dark, Interactive, Dashboard layouts
- 📈 **6 Chart Types** - Auto-generated visualizations (PNG format)
- 🗂️ **Organized Output** - Event-specific folders with all data
- 🔍 **Smart Filtering** - Removes invalid/burn addresses automatically
- 🎯 **Flexible Options** - Customize holders count, output directory, and more

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/polyclaudescrapep.git
cd polyclaudescrapep

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```bash
# Simple fetch - save to CSV and JSON
python polymarket_pipeline.py "https://polymarket.com/event/event-slug"

# With terminal display
python polymarket_pipeline.py "URL" --display

# Generate HTML report with charts
python polymarket_pipeline.py "URL" --html dashboard --charts --top 15
```

## Command-Line Options

| Option | Short | Description | Default |
|---------|---------|---------------|-----------|
| `event_url` | *(position)* | Polymarket event URL (required) | - |
| `--top N` | `-n` | Number of top holders per outcome | `10` |
| `--output DIR` | `-o` | Output directory path | `.` (current) |
| `--display` | `-d` | Show formatted tables in terminal | `false` |
| `--html [TEMPLATE]` | - | Export HTML report: `minimal`, `dark`, `interactive`, `dashboard` | - |
| `--charts` | - | Generate visualization charts (PNG files) | `false` |
| `--theme [THEME]` | - | Color theme: `neon`, `minimal`, `light`, `high-contrast` (or `list` to see all) | - |

## HTML Templates

### 1. Minimal (Default)
Clean white professional design with purple gradient header. Perfect for reports and sharing.

```bash
python polymarket_pipeline.py "URL" --html minimal
```

### 2. Dark
GitHub-inspired dark theme. Easy on the eyes for extended viewing.

```bash
python polymarket_pipeline.py "URL" --html dark
```

### 3. Interactive
**Most feature-rich template** with JavaScript-powered features:
- 🔍 Real-time search by wallet or username
- 🎛️ Filter buttons (All / YES / NO)
- ↕️ Sortable columns (click headers)
- 🔗 **Clickable profile links** - Click username/wallet to view Polymarket profile
- 📱 Responsive design

```bash
python polymarket_pipeline.py "URL" --html interactive
```

### 4. Dashboard ⭐ NEW!
Modern trading terminal aesthetic with side-by-side YES/NO comparison:
- Two-column layout for direct comparison
- Group summary with total shares and PnL
- Compact tables with monospace fonts
- Status indicator animation
- 🔗 **Clickable profile links** - Click username/wallet to view Polymarket profile
- Professional dark theme

```bash
python polymarket_pipeline.py "URL" --html dashboard
```

**Note:** All templates include clickable links to Polymarket profiles. Click on any wallet address or username to open their profile in a new tab.

## Chart Types

Automatically generates **6 visualization types** when using `--charts`:

| Chart | Description |
|-------|-------------|
| **Top Holders Bar** | Horizontal bar chart of holders by position size |
| **Outcome Pie** | Dual pie charts showing distribution by count and shares |
| **PnL Scatter** | Position size vs trader PnL correlation plot |
| **Top PnL Bar** | Horizontal bar chart of top traders by PnL |
| **Outcome Comparison** | Side-by-side comparison of YES vs NO metrics |
| **PnL Bubble Map** | 3D spheres showing total PnL comparison by outcome |

Charts are automatically embedded in HTML exports when using both `--html` and `--charts` together.

## Color Themes

Apply themes across terminal display, HTML exports, and chart generation.

### Available Themes

| Theme | Description | Best For |
|-------|-------------|------------|
| `neon` | Vibrant cyberpunk aesthetic | Terminal display, tech demos |
| `minimal` | Clean monochrome with muted accents | Professional reports |
| `light` | Professional bright theme | Presentations, printing |
| `high-contrast` | Maximum contrast for accessibility | Visual impairments |

### Using Themes

```bash
# List all available themes
python polymarket_pipeline.py --theme list

# Apply theme to terminal display
python polymarket_pipeline.py "URL" --display --theme neon

# Apply theme to HTML export
python polymarket_pipeline.py "URL" --html dark --theme high-contrast

# Apply theme to charts
python polymarket_pipeline.py "URL" --charts --theme light
```

### Custom Themes

Create your own theme by adding a JSON file to `themes/` directory:

**File:** `themes/my-theme.json`
```json
{
  "name": "My Custom Theme",
  "id": "my-theme",
  "description": "Description of your theme",
  "terminal": {
    "yes_color": "#00ffff",
    "no_color": "#ff00ff",
    "positive_pnl": "#00ff00",
    "negative_pnl": "#ff3366"
  },
  "html": {
    "background": "#0a0e17",
    "text": "#e6edf3"
  },
  "charts": {
    "yes_color": "#00ffff",
    "no_color": "#ff00ff"
  }
}
```

Use it: `python polymarket_pipeline.py "URL" --theme my-theme`

## Output Structure

All outputs are organized in event-specific folders:

```
{event_slug}/
├── holders.csv          # Raw data (comma-separated values)
├── holders.json         # Structured data (JSON format)
├── holders.html         # HTML report (if --html used)
└── charts/             # Visualization charts (if --charts used)
    ├── {event_slug}_top_holders.png
    ├── {event_slug}_outcome_pie.png
    ├── {event_slug}_pnl_scatter.png
    ├── {event_slug}_top_pnl.png
    ├── {event_slug}_comparison.png
    └── {event_slug}_pnl_bubble.png
```

## Data Format

### CSV / JSON Fields

| Field | Type | Description |
|-------|------|-------------|
| `outcome` | string | YES or NO |
| `holder` | string | Shortened wallet address (e.g., `0x1234...abcd`) |
| `shares_held` | integer | Number of shares held |
| `trader_all_time_pnl` | float | All-time profit/loss in USD |
| `pnl_display` | string | Formatted PnL (e.g., `+$1.3M`, `-$420K`) |
| `username` | string | Polymarket username (if public) |
| `wallet_address` | string | Full wallet address for profile lookup |
| `source` | string | Data source (`api` or `scraped`) |

### PnL Display Format

- `+$X.XM` - Positive millions
- `+$XK` - Positive thousands
- `-$X.XM` - Negative millions
- `-$XK` - Negative thousands
- `N/A` - No PnL data available

## Usage Examples

### Social Media Content Creation

```bash
# Get data with display and generate charts
python polymarket_pipeline.py "URL" --display --charts --top 20

# Create interactive HTML for sharing
python polymarket_pipeline.py "URL" --html interactive --charts
```

### Professional Reports

```bash
# Clean minimal template with light theme
python polymarket_pipeline.py "URL" --html minimal --theme light --top 15

# Export to custom directory
python polymarket_pipeline.py "URL" --output ./reports --html dark
```

### Data Analysis

```bash
# Generate JSON for programmatic analysis
python polymarket_pipeline.py "URL" --top 50

# Use in Python
import json
with open('event_slug/holders.json', 'r') as f:
    data = json.load(f)

# Filter for high PnL traders
winners = [h for h in data if h.get('trader_all_time_pnl', 0) > 100_000]
```

### Quick Terminal View

```bash
# Fast terminal display with neon theme
python polymarket_pipeline.py "URL" --display --theme neon

# High contrast for accessibility
python polymarket_pipeline.py "URL" --display --theme high-contrast
```

### Complete Export (Everything)

```bash
# All features combined
python polymarket_pipeline.py "URL" \
  --display \
  --html dashboard \
  --charts \
  --top 20 \
  --theme neon
```

## Module Structure

```
polyclaudescrapep/
├── polymarket_pipeline.py    # Main entry point
├── theme_manager.py          # Theme system manager
├── display_utils.py          # Terminal display (Rich)
├── html_export.py            # HTML export (4 templates)
├── chart_generator.py         # Chart generation (6 types)
├── pnl_fetcher.py           # PnL data fetching
├── example_usage.py          # Programmatic usage demo
├── themes/                  # Theme definitions
│   ├── neon.json
│   ├── minimal.json
│   ├── light.json
│   └── high-contrast.json
├── requirements.txt          # Python dependencies
└── README.md               # This file
```

## Data Sources

| Source | Purpose | Type |
|---------|-----------|------|
| [Gamma API](https://gamma-api.polymarket.com/markets) | Market metadata (question, end date, condition ID) | REST API |
| [Holders API](https://data-api.polymarket.com/holders) | Top holders data by outcome | REST API |
| Polymarket profile pages | Trader all-time PnL | Web scraping |

## Advanced Features

### Smart Holder Filtering

Automatically filters out invalid/burn addresses:
- Removes holders with >100K shares but no PnL/username
- Fetches 50% more than requested to account for filtering
- Returns exactly requested N holders per outcome after filtering

### PnL Enrichment

Trader PnL is fetched by scraping Polymarket profile pages:
- More reliable than subgraph queries
- No API rate limits
- Works for any wallet address
- Shows same data users see on website

### Programmatic Usage

```python
from polymarket_pipeline import fetch_event_data, get_outcome_holders, enrich_with_pnl

# Fetch market data
event = fetch_event_data("https://polymarket.com/event/slug")

# Get holders
holders = get_outcome_holders(event['condition_id'], top_n=20)

# Enrich with PnL
holders = enrich_with_pnl(holders, top_n=20)

# Use data
for holder in holders:
    print(f"{holder.holder}: {holder.shares_held} shares, PnL: {holder.pnl_display}")
```

## Dependencies

```
requests>=2.31.0    # HTTP requests
tabulate>=0.9.0     # Table formatting (optional)
rich>=13.7.0         # Terminal display (optional)
matplotlib>=3.7.0     # Chart generation (optional)
numpy>=1.24.0        # Numerical operations (optional)
```

**Note:** Only `requests` is strictly required. Other dependencies enable optional features.

## Troubleshooting

### Charts not generating
```bash
# Install matplotlib
pip install matplotlib numpy
```

### Terminal display looks wrong
```bash
# Install rich for better display
pip install rich
```

### PnL data showing N/A
- Profile may be private
- Wallet may not have trading history
- Network timeout (re-run command)

### Windows encoding issues
The pipeline automatically handles UTF-8 encoding on Windows. If you see character issues:

```bash
# Set console code page to UTF-8
chcp 65001
```

## Contributing

Contributions welcome! Areas for improvement:
- Additional chart types
- More HTML templates
- New color themes
- Performance optimizations
- Additional data sources

## License

MIT License - feel free to use this project for any purpose.

## Acknowledgments

- Data provided by [Polymarket](https://polymarket.com)
- Charts generated with [Matplotlib](https://matplotlib.org/)
- Terminal display powered by [Rich](https://rich.readthedocs.io/)

---

**Made for the Polymarket community** 🎲
