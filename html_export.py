"""
HTML Export Module for Polymarket Data Pipeline

Exports holder data to HTML with 4 template options:
- minimal: Clean white professional design
- dark: GitHub-inspired dark theme
- interactive: JavaScript-powered with search/filters
- dashboard: Two-column layout for direct comparison
"""

import base64
from typing import List, Dict, Optional


def get_profile_url(wallet_address: str) -> str:
    """Generate Polymarket profile URL from wallet address with referral code."""
    if not wallet_address or wallet_address == "0x0000000000000000000000000000000000000000":
        return "#"
    # Ensure 0x prefix
    if not wallet_address.startswith("0x"):
        wallet_address = "0x" + wallet_address
    return f"https://polymarket.com/@{wallet_address}?via=cvxv666"


def export_html(
    holders: List[Dict],
    question: str,
    event_url: str = "",
    output_path: str = "holders.html",
    template: str = "minimal",
    charts: Optional[Dict] = None
) -> None:
    """
    Export holder data to HTML file.

    Args:
        holders: List of holder dictionaries with keys: outcome, holder, shares_held,
                 trader_all_time_pnl, pnl_display, username, wallet_address
        question: Event question/title
        event_url: Original Polymarket event URL
        output_path: Where to save the HTML file
        template: Template to use (minimal, dark, interactive, dashboard)
        charts: Optional dict of chart names to base64-encoded image data
    """
    # Calculate summary statistics
    yes_holders = [h for h in holders if h.get('outcome') == 'YES']
    no_holders = [h for h in holders if h.get('outcome') == 'NO']

    yes_shares = sum(h.get('shares_held', 0) for h in yes_holders)
    no_shares = sum(h.get('shares_held', 0) for h in no_holders)

    yes_pnl = sum(h.get('trader_all_time_pnl', 0) or 0 for h in yes_holders)
    no_pnl = sum(h.get('trader_all_time_pnl', 0) or 0 for h in no_holders)

    # Get template content
    if template == "dark":
        html_content = _build_dark_template(
            holders, question, yes_holders, no_holders, yes_shares, no_shares, yes_pnl, no_pnl, charts
        )
    elif template == "interactive":
        html_content = _build_interactive_template(
            holders, question, yes_holders, no_holders, yes_shares, no_shares, yes_pnl, no_pnl, charts
        )
    elif template == "dashboard":
        html_content = _build_dashboard_template(
            holders, question, yes_holders, no_holders, yes_shares, no_shares, yes_pnl, no_pnl, charts
        )
    else:  # minimal (default)
        html_content = _build_minimal_template(
            holders, question, yes_holders, no_holders, yes_shares, no_shares, yes_pnl, no_pnl, charts
        )

    # Write to file with UTF-8 BOM for Windows compatibility
    with open(output_path, 'w', encoding='utf-8-sig') as f:
        f.write(html_content)


def _build_holder_rows(holders: List[Dict]) -> str:
    """Build HTML table rows for holders with clickable profile links."""
    rows = []
    for h in holders:
        profile_url = get_profile_url(h.get('wallet_address', ''))
        pnl_class = 'pnl-positive' if h.get('trader_all_time_pnl', 0) > 0 else 'pnl-negative' if h.get('trader_all_time_pnl', 0) < 0 else 'pnl-neutral'
        pnl_display = h.get('pnl_display', 'N/A')

        rows.append(f"""                <tr>
                <td class="holder"><a href="{profile_url}" target="_blank" class="holder-link">{h.get('holder', 'N/A')}</a></td>
                <td class="shares">{h.get('shares_held', 0):,}</td>
                <td class="{pnl_class}">{pnl_display}</td>
                <td class="username"><a href="{profile_url}" target="_blank" class="username-link">{h.get('username', 'N/A')}</a></td>
            </tr>""")

    return ''.join(rows)


def _build_minimal_template(
    holders: List[Dict], question: str,
    yes_holders: List[Dict], no_holders: List[Dict],
    yes_shares: int, no_shares: int,
    yes_pnl: float, no_pnl: float,
    charts: Optional[Dict]
) -> str:
    """Build minimal template (clean white professional design)."""

    yes_rows = _build_holder_rows(yes_holders)
    no_rows = _build_holder_rows(no_holders)

    # Build charts section if available
    charts_html = ""
    if charts:
        charts_html = _build_charts_section(charts, "minimal")

    total_holders = len(holders)
    yes_count = len(yes_holders)
    no_count = len(no_holders)
    combined_pnl = yes_pnl + no_pnl

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{question} - Polymarket Holders</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #f5f7fa;
            color: #2c3e50;
            line-height: 1.6;
            padding: 20px;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 2px 20px rgba(0,0,0,0.08);
            overflow: hidden;
        }}

        header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 32px 40px;
            text-align: center;
        }}

        h1 {{
            font-size: 28px;
            font-weight: 700;
            margin-bottom: 8px;
        }}

        .subtitle {{
            font-size: 14px;
            opacity: 0.9;
        }}

        .stats {{
            display: flex;
            justify-content: space-around;
            padding: 32px;
            background: #f8f9fa;
            border-bottom: 1px solid #e9ecef;
        }}

        .stat {{
            text-align: center;
        }}

        .stat-value {{
            font-size: 32px;
            font-weight: 700;
            color: #667eea;
        }}

        .stat-label {{
            font-size: 12px;
            color: #6c757d;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-top: 4px;
        }}

        .section {{
            padding: 32px 40px;
        }}

        .section-title {{
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 20px;
            color: #2c3e50;
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .outcome-yes {{
            color: #28a745;
        }}

        .outcome-no {{
            color: #dc3545;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 16px;
        }}

        th {{
            background: #f8f9fa;
            padding: 14px 16px;
            text-align: left;
            font-weight: 600;
            font-size: 12px;
            color: #6c757d;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            border-bottom: 2px solid #dee2e6;
        }}

        td {{
            padding: 14px 16px;
            border-bottom: 1px solid #e9ecef;
        }}

        tr:hover {{
            background: #f8f9fa;
        }}

        .pnl-positive {{
            color: #28a745;
            font-weight: 600;
        }}

        .pnl-negative {{
            color: #dc3545;
            font-weight: 600;
        }}

        .pnl-neutral {{
            color: #6c757d;
        }}

        .shares {{
            font-family: "SF Mono", Monaco, monospace;
            color: #495057;
        }}

        .holder {{
            font-family: "SF Mono", Monaco, monospace;
            font-size: 13px;
            color: #667eea;
        }}

        .holder-link {{
            color: #667eea;
            text-decoration: none;
            font-weight: 500;
        }}

        .holder-link:hover {{
            text-decoration: underline;
            color: #764ba2;
        }}

        .username {{
            color: #495057;
        }}

        .username-link {{
            color: #495057;
            text-decoration: none;
        }}

        .username-link:hover {{
            text-decoration: underline;
        }}

        /* Charts Section */
        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(700px, 1fr));
            gap: 20px;
            margin-top: 16px;
        }}

        .chart-card {{
            background: #f8f9fa;
            border-radius: 8px;
            padding: 16px;
            border: 1px solid #e9ecef;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            transition: all 0.2s ease;
        }}

        .chart-card:hover {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            transform: translateY(-2px);
        }}

        .chart-title {{
            font-size: 13px;
            font-weight: 600;
            color: #495057;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            text-align: center;
        }}

        .chart-image {{
            width: 100%;
            height: auto;
            border-radius: 4px;
            display: block;
        }}

        footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            font-size: 12px;
            color: #6c757d;
            border-top: 1px solid #e9ecef;
        }}

        {charts.get('styles', '') if charts else ''}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>{question}</h1>
            <div class="subtitle">Polymarket Holder Analysis</div>
        </header>

        <div class="stats">
            <div class="stat">
                <div class="stat-value">{total_holders}</div>
                <div class="stat-label">Total Holders</div>
            </div>
            <div class="stat">
                <div class="stat-value">{yes_count}</div>
                <div class="stat-label">YES Holders</div>
            </div>
            <div class="stat">
                <div class="stat-value">{no_count}</div>
                <div class="stat-label">NO Holders</div>
            </div>
            <div class="stat">
                <div class="stat-value">{yes_shares:,}</div>
                <div class="stat-label">YES Shares</div>
            </div>
            <div class="stat">
                <div class="stat-value">{no_shares:,}</div>
                <div class="stat-label">NO Shares</div>
            </div>
        </div>

        <div class="section">
            <div class="section-title">
                <span class="outcome-yes">●</span>
                <span>YES Outcome Holders</span>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Holder</th>
                        <th>Shares</th>
                        <th>PnL</th>
                        <th>Username</th>
                    </tr>
                </thead>
                <tbody>
                    {yes_rows}
                </tbody>
            </table>
        </div>

        <div class="section">
            <div class="section-title">
                <span class="outcome-no">●</span>
                <span>NO Outcome Holders</span>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Holder</th>
                        <th>Shares</th>
                        <th>PnL</th>
                        <th>Username</th>
                    </tr>
                </thead>
                <tbody>
                    {no_rows}
                </tbody>
            </table>
        </div>

        {charts_html}

        <footer>
            Data from Polymarket | Generated by Polyclaudescrapep
        </footer>
    </div>
</body>
</html>'''


def _build_dark_template(
    holders: List[Dict], question: str,
    yes_holders: List[Dict], no_holders: List[Dict],
    yes_shares: int, no_shares: int,
    yes_pnl: float, no_pnl: float,
    charts: Optional[Dict]
) -> str:
    """Build dark template (GitHub-inspired dark theme)."""

    yes_rows = _build_holder_rows(yes_holders)
    no_rows = _build_holder_rows(no_holders)

    # Build charts section if available
    charts_html = ""
    if charts:
        charts_html = _build_charts_section(charts, "dark")

    total_holders = len(holders)
    yes_count = len(yes_holders)
    no_count = len(no_holders)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{question} - Polymarket Holders</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #0a0e17;
            color: #e6edf3;
            line-height: 1.5;
            padding: 16px;
        }}

        .container {{
            max-width: 1800px;
            margin: 0 auto;
            background: #0d1117;
            border-radius: 8px;
            border: 1px solid #21262d;
            overflow: hidden;
        }}

        header {{
            background: linear-gradient(180deg, #161b22 0%, #0d1117 100%);
            padding: 24px 32px;
            border-bottom: 1px solid #21262d;
        }}

        h1 {{
            font-size: 20px;
            font-weight: 600;
            color: #f0f6fc;
            margin-bottom: 8px;
        }}

        .meta {{
            font-size: 12px;
            color: #7d8590;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .section {{
            padding: 24px 32px;
            border-bottom: 1px solid #21262d;
        }}

        .section-title {{
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 16px;
            color: #f0f6fc;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .outcome-yes {{
            color: #3fb950;
        }}

        .outcome-no {{
            color: #f85149;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
        }}

        th {{
            background: #161b22;
            padding: 10px 12px;
            text-align: left;
            font-weight: 600;
            font-size: 11px;
            color: #7d8590;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            border-bottom: 1px solid #21262d;
        }}

        td {{
            padding: 10px 12px;
            border-bottom: 1px solid #21262d;
        }}

        tr:last-child td {{
            border-bottom: none;
        }}

        tr:hover {{
            background: #161b22;
        }}

        .pnl-positive {{
            color: #3fb950;
            font-weight: 600;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .pnl-negative {{
            color: #f85149;
            font-weight: 600;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .pnl-neutral {{
            color: #7d8590;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .shares {{
            font-family: "SF Mono", Monaco, monospace;
            color: #c9d1d9;
            font-variant-numeric: tabular-nums;
        }}

        .holder {{
            font-family: "SF Mono", Monaco, monospace;
            font-size: 11px;
            color: #58a6ff;
        }}

        .holder-link {{
            color: #58a6ff;
            text-decoration: none;
            font-weight: 500;
        }}

        .holder-link:hover {{
            text-decoration: underline;
            color: #79b8ff;
        }}

        .username {{
            color: #8b949e;
            font-size: 12px;
        }}

        .username-link {{
            color: #8b949e;
            text-decoration: none;
        }}

        .username-link:hover {{
            text-decoration: underline;
        }}

        /* Charts Section */
        .charts-section {{
            background: #080c10;
            padding: 24px 32px;
        }}

        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(700px, 1fr));
            gap: 20px;
            margin-top: 16px;
        }}

        .chart-card {{
            background: #0d1117;
            border-radius: 6px;
            padding: 16px;
            border: 1px solid #21262d;
            transition: all 0.2s ease;
        }}

        .chart-card:hover {{
            border-color: #388bfd;
            box-shadow: 0 0 20px rgba(56, 139, 253, 0.15);
        }}

        .chart-title {{
            font-size: 12px;
            font-weight: 600;
            color: #7d8590;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            text-align: center;
        }}

        .chart-image {{
            width: 100%;
            height: auto;
            border-radius: 4px;
            display: block;
        }}

        .section-title {{
            font-size: 13px;
            font-weight: 600;
            color: #f0f6fc;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .section-title::after {{
            content: '';
            flex: 1;
            height: 1px;
            background: #21262d;
        }}

        footer {{
            background: #0d1117;
            padding: 16px 32px;
            text-align: center;
            font-size: 11px;
            color: #484f58;
            border-top: 1px solid #21262d;
        }}

        {charts.get('styles', '') if charts else ''}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>{question}</h1>
            <div class="meta">Polymarket Holder Analysis</div>
        </header>

        <div class="section">
            <div class="section-title">
                <span class="outcome-yes">●</span>
                <span>YES Outcome</span>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Holder</th>
                        <th>Shares</th>
                        <th>PnL</th>
                        <th>Username</th>
                    </tr>
                </thead>
                <tbody>
                    {yes_rows}
                </tbody>
            </table>
        </div>

        <div class="section">
            <div class="section-title">
                <span class="outcome-no">●</span>
                <span>NO Outcome</span>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Holder</th>
                        <th>Shares</th>
                        <th>PnL</th>
                        <th>Username</th>
                    </tr>
                </thead>
                <tbody>
                    {no_rows}
                </tbody>
            </table>
        </div>

        {charts_html}

        <footer>
            Data from Polymarket | Generated by Polyclaudescrapep
        </footer>
    </div>
</body>
</html>'''


def _build_interactive_template(
    holders: List[Dict], question: str,
    yes_holders: List[Dict], no_holders: List[Dict],
    yes_shares: int, no_shares: int,
    yes_pnl: float, no_pnl: float,
    charts: Optional[Dict]
) -> str:
    """Build interactive template with JavaScript search and filters."""

    # Build rows for both outcomes
    all_rows = []
    for h in holders:
        profile_url = get_profile_url(h.get('wallet_address', ''))
        outcome = h.get('outcome', 'UNKNOWN')
        pnl_class = 'pnl-positive' if h.get('trader_all_time_pnl', 0) > 0 else 'pnl-negative' if h.get('trader_all_time_pnl', 0) < 0 else 'pnl-neutral'
        pnl_display = h.get('pnl_display', 'N/A')

        row = f'''                <tr data-outcome="{outcome}" data-wallet="{h.get('wallet_address', '').lower()}" data-username="{h.get('username', '').lower()}">
                    <td class="holder"><a href="{profile_url}" target="_blank" class="holder-link">{h.get('holder', 'N/A')}</a></td>
                    <td class="outcome-{outcome.lower()}">{outcome}</td>
                    <td class="shares">{h.get('shares_held', 0):,}</td>
                    <td class="{pnl_class}">{pnl_display}</td>
                    <td class="username"><a href="{profile_url}" target="_blank" class="username-link">{h.get('username', 'N/A')}</a></td>
                </tr>'''
        all_rows.append(row)

    rows_html = ''.join(all_rows)

    # Build charts section if available
    charts_html = ""
    if charts:
        charts_html = _build_charts_section(charts, "interactive")

    total_holders = len(holders)
    yes_count = len(yes_holders)
    no_count = len(no_holders)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{question} - Polymarket Holders</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #0a0e17;
            color: #e6edf3;
            line-height: 1.5;
            padding: 16px;
        }}

        .container {{
            max-width: 1800px;
            margin: 0 auto;
            background: #0d1117;
            border-radius: 8px;
            border: 1px solid #21262d;
            overflow: hidden;
        }}

        header {{
            background: linear-gradient(180deg, #161b22 0%, #0d1117 100%);
            padding: 24px 32px;
            border-bottom: 1px solid #21262d;
        }}

        h1 {{
            font-size: 20px;
            font-weight: 600;
            color: #f0f6fc;
            margin-bottom: 8px;
        }}

        .meta {{
            font-size: 12px;
            color: #7d8590;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .controls {{
            padding: 20px 32px;
            background: #161b22;
            border-bottom: 1px solid #21262d;
            display: flex;
            gap: 16px;
            flex-wrap: wrap;
            align-items: center;
        }}

        .search-box {{
            flex: 1;
            min-width: 250px;
        }}

        .search-box input {{
            width: 100%;
            padding: 8px 12px;
            background: #0d1117;
            border: 1px solid #21262d;
            border-radius: 4px;
            color: #e6edf3;
            font-size: 13px;
        }}

        .search-box input:focus {{
            outline: none;
            border-color: #388bfd;
        }}

        .filters {{
            display: flex;
            gap: 8px;
        }}

        .filter-btn {{
            padding: 8px 16px;
            background: #21262d;
            border: 1px solid #30363d;
            border-radius: 4px;
            color: #7d8590;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s;
        }}

        .filter-btn:hover {{
            background: #30363d;
        }}

        .filter-btn.active {{
            background: #238636;
            border-color: #238636;
            color: #f0f6fc;
        }}

        .section {{
            padding: 24px 32px;
        }}

        .section-title {{
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 16px;
            color: #f0f6fc;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
        }}

        th {{
            background: #161b22;
            padding: 10px 12px;
            text-align: left;
            font-weight: 600;
            font-size: 11px;
            color: #7d8590;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            border-bottom: 1px solid #21262d;
            cursor: pointer;
            user-select: none;
        }}

        th:hover {{
            background: #21262d;
        }}

        td {{
            padding: 10px 12px;
            border-bottom: 1px solid #21262d;
        }}

        tr:hover {{
            background: #161b22;
        }}

        tr.hidden {{
            display: none;
        }}

        .outcome-yes {{
            color: #3fb950;
            font-weight: 600;
        }}

        .outcome-no {{
            color: #f85149;
            font-weight: 600;
        }}

        .pnl-positive {{
            color: #3fb950;
            font-weight: 600;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .pnl-negative {{
            color: #f85149;
            font-weight: 600;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .pnl-neutral {{
            color: #7d8590;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .shares {{
            font-family: "SF Mono", Monaco, monospace;
            color: #c9d1d9;
            font-variant-numeric: tabular-nums;
        }}

        .holder {{
            font-family: "SF Mono", Monaco, monospace;
            font-size: 11px;
            color: #58a6ff;
        }}

        .holder-link {{
            color: #58a6ff;
            text-decoration: none;
            font-weight: 500;
        }}

        .holder-link:hover {{
            text-decoration: underline;
            color: #79b8ff;
        }}

        .username {{
            color: #8b949e;
            font-size: 12px;
        }}

        .username-link {{
            color: #8b949e;
            text-decoration: none;
        }}

        .username-link:hover {{
            text-decoration: underline;
        }}

        /* Charts Section */
        .charts-section {{
            background: #080c10;
            padding: 24px 32px;
        }}

        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(700px, 1fr));
            gap: 20px;
            margin-top: 16px;
        }}

        .chart-card {{
            background: #0d1117;
            border-radius: 6px;
            padding: 16px;
            border: 1px solid #21262d;
            transition: all 0.2s ease;
        }}

        .chart-card:hover {{
            border-color: #388bfd;
            box-shadow: 0 0 20px rgba(56, 139, 253, 0.15);
        }}

        .chart-title {{
            font-size: 12px;
            font-weight: 600;
            color: #7d8590;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            text-align: center;
        }}

        .chart-image {{
            width: 100%;
            height: auto;
            border-radius: 4px;
            display: block;
        }}

        .section-title {{
            font-size: 13px;
            font-weight: 600;
            color: #f0f6fc;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .section-title::after {{
            content: '';
            flex: 1;
            height: 1px;
            background: #21262d;
        }}

        footer {{
            background: #0d1117;
            padding: 16px 32px;
            text-align: center;
            font-size: 11px;
            color: #484f58;
            border-top: 1px solid #21262d;
        }}

        {charts.get('styles', '') if charts else ''}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>{question}</h1>
            <div class="meta">Polymarket Holder Analysis | {total_holders} Total ({yes_count} YES, {no_count} NO)</div>
        </header>

        <div class="controls">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="Search by wallet or username...">
            </div>
            <div class="filters">
                <button class="filter-btn active" data-filter="all">All</button>
                <button class="filter-btn" data-filter="YES">YES</button>
                <button class="filter-btn" data-filter="NO">NO</button>
            </div>
        </div>

        <div class="section">
            <table>
                <thead>
                    <tr>
                        <th data-sort="holder">Holder</th>
                        <th data-sort="outcome">Outcome</th>
                        <th data-sort="shares">Shares</th>
                        <th data-sort="pnl">PnL</th>
                        <th data-sort="username">Username</th>
                    </tr>
                </thead>
                <tbody id="holdersTable">
                    {rows_html}
                </tbody>
            </table>
        </div>

        {charts_html}

        <footer>
            Data from Polymarket | Generated by Polyclaudescrapep
        </footer>
    </div>

    <script>
        // Search functionality
        const searchInput = document.getElementById('searchInput');
        const table = document.getElementById('holdersTable');
        const rows = table.getElementsByTagName('tr');

        searchInput.addEventListener('input', function() {{
            const query = this.value.toLowerCase();

            Array.from(rows).forEach(row => {{
                const wallet = row.getAttribute('data-wallet') || '';
                const username = row.getAttribute('data-username') || '';
                const matches = wallet.includes(query) || username.includes(query);

                if (matches) {{
                    row.classList.remove('hidden');
                }} else {{
                    row.classList.add('hidden');
                }}
            }});
        }});

        // Filter buttons
        const filterBtns = document.querySelectorAll('.filter-btn');
        filterBtns.forEach(btn => {{
            btn.addEventListener('click', function() {{
                filterBtns.forEach(b => b.classList.remove('active'));
                this.classList.add('active');

                const filter = this.getAttribute('data-filter');

                Array.from(rows).forEach(row => {{
                    const outcome = row.getAttribute('data-outcome');

                    if (filter === 'all' || outcome === filter) {{
                        row.classList.remove('hidden');
                    }} else {{
                        row.classList.add('hidden');
                    }}
                }});
            }});
        }});

        // Sortable columns
        const headers = document.querySelectorAll('th[data-sort]');
        let sortDirection = {{}};

        headers.forEach(header => {{
            header.addEventListener('click', function() {{
                const sortKey = this.getAttribute('data-sort');
                const table = this.closest('table');
                const tbody = table.querySelector('tbody');
                const rows = Array.from(tbody.querySelectorAll('tr')).filter(r => !r.classList.contains('hidden'));

                // Toggle sort direction
                sortDirection[sortKey] = sortDirection[sortKey] === 'asc' ? 'desc' : 'asc';
                const direction = sortDirection[sortKey];

                rows.sort((a, b) => {{
                    let aVal, bVal;

                    if (sortKey === 'shares') {{
                        aVal = parseInt(a.querySelector('.shares').textContent.replace(/,/g, ''));
                        bVal = parseInt(b.querySelector('.shares').textContent.replace(/,/g, ''));
                    }} else {{
                        aVal = a.querySelector(`td:nth-child(${{sortKey === 'holder' ? 1 : sortKey === 'outcome' ? 2 : sortKey === 'shares' ? 3 : sortKey === 'pnl' ? 4 : 5}})`).textContent.trim();
                        bVal = b.querySelector(`td:nth-child(${{sortKey === 'holder' ? 1 : sortKey === 'outcome' ? 2 : sortKey === 'shares' ? 3 : sortKey === 'pnl' ? 4 : 5}})`).textContent.trim();
                    }}

                    if (direction === 'asc') {{
                        return aVal > bVal ? 1 : -1;
                    }} else {{
                        return aVal < bVal ? 1 : -1;
                    }}
                }});

                rows.forEach(row => tbody.appendChild(row));
            }});
        }});
    </script>
</body>
</html>'''


def _build_dashboard_template(
    holders: List[Dict], question: str,
    yes_holders: List[Dict], no_holders: List[Dict],
    yes_shares: int, no_shares: int,
    yes_pnl: float, no_pnl: float,
    charts: Optional[Dict]
) -> str:
    """Build dashboard template with two-column YES/NO comparison."""

    yes_rows = _build_holder_rows(yes_holders)
    no_rows = _build_holder_rows(no_holders)

    # Build charts section if available
    charts_html = ""
    if charts:
        charts_html = _build_charts_section(charts, "dashboard")

    total_holders = len(holders)
    yes_count = len(yes_holders)
    no_count = len(no_holders)
    combined_pnl = yes_pnl + no_pnl

    # Format PnL for display
    def format_pnl(val):
        if val >= 1_000_000:
            return f"${val/1_000_000:.1f}M"
        elif val >= 1_000:
            return f"${val/1_000:.0f}K"
        else:
            return f"${val:.0f}"

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{question} - Polymarket Holders</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #0a0e17;
            color: #e6edf3;
            line-height: 1.5;
            padding: 16px;
        }}

        .container {{
            max-width: 1800px;
            margin: 0 auto;
            background: #0d1117;
            border-radius: 8px;
            border: 1px solid #21262d;
            overflow: hidden;
        }}

        header {{
            background: linear-gradient(180deg, #161b22 0%, #0d1117 100%);
            padding: 24px 32px;
            border-bottom: 1px solid #21262d;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .header-left {{
            display: flex;
            align-items: center;
            gap: 16px;
        }}

        .status-indicator {{
            width: 8px;
            height: 8px;
            background: #3fb950;
            border-radius: 50%;
            box-shadow: 0 0 8px rgba(63, 185, 80, 0.5);
            animation: pulse 2s ease-in-out infinite;
        }}

        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.5; }}
        }}

        h1 {{
            font-size: 20px;
            font-weight: 600;
            color: #f0f6fc;
            letter-spacing: -0.3px;
        }}

        .meta {{
            font-size: 12px;
            color: #7d8590;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
            gap: 12px;
            padding: 24px;
            background: #080c10;
        }}

        .stat-card {{
            background: #161b22;
            padding: 16px;
            border-radius: 8px;
            border: 1px solid #21262d;
            text-align: center;
        }}

        .stat-value {{
            font-size: 24px;
            font-weight: 700;
            color: #f0f6fc;
            font-family: "SF Mono", Monaco, monospace;
            letter-spacing: -0.5px;
        }}

        .stat-label {{
            font-size: 11px;
            color: #7d8590;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            margin-top: 5px;
        }}

        .outcome-groups {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            padding: 24px;
        }}

        .outcome-group {{
            background: #0d1117;
            border-radius: 6px;
            overflow: hidden;
        }}

        .group-yes {{
            border: 1px solid rgba(63, 185, 80, 0.3);
        }}

        .group-no {{
            border: 1px solid rgba(248, 81, 73, 0.3);
        }}

        .group-header {{
            padding: 16px 20px;
            border-bottom: 1px solid #21262d;
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .group-indicator {{
            width: 10px;
            height: 10px;
            border-radius: 50%;
        }}

        .group-yes .group-indicator {{
            background: #3fb950;
            box-shadow: 0 0 10px rgba(63, 185, 80, 0.4);
        }}

        .group-no .group-indicator {{
            background: #f85149;
            box-shadow: 0 0 10px rgba(248, 81, 73, 0.4);
        }}

        .group-title {{
            font-size: 13px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            color: #f0f6fc;
        }}

        .group-summary {{
            padding: 16px 20px;
            background: #161b22;
            border-top: 1px solid #21262d;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}

        .summary-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 0;
        }}

        .summary-label {{
            font-size: 11px;
            color: #7d8590;
            text-transform: uppercase;
            letter-spacing: 1px;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .summary-value {{
            font-size: 18px;
            font-weight: 700;
            font-family: "SF Mono", Monaco, monospace;
            letter-spacing: -0.5px;
        }}

        .group-yes .summary-shares {{
            color: #3fb950;
        }}

        .group-no .summary-shares {{
            color: #f85149;
        }}

        .summary-pnl-positive {{
            color: #3fb950;
        }}

        .summary-pnl-negative {{
            color: #f85149;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
        }}

        th {{
            background: #161b22;
            padding: 10px 12px;
            text-align: left;
            font-weight: 600;
            font-size: 11px;
            color: #7d8590;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            border-bottom: 1px solid #21262d;
        }}

        td {{
            padding: 10px 12px;
            border-bottom: 1px solid #21262d;
        }}

        tr:last-child td {{
            border-bottom: none;
        }}

        tr:hover {{
            background: #161b22;
        }}

        .pnl-positive {{
            color: #3fb950;
            font-weight: 600;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .pnl-negative {{
            color: #f85149;
            font-weight: 600;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .pnl-neutral {{
            color: #7d8590;
            font-family: "SF Mono", Monaco, monospace;
        }}

        .shares {{
            font-family: "SF Mono", Monaco, monospace;
            color: #c9d1d9;
            font-variant-numeric: tabular-nums;
        }}

        .holder {{
            font-family: "SF Mono", Monaco, monospace;
            font-size: 11px;
            color: #58a6ff;
        }}

        .holder-link {{
            color: #58a6ff;
            text-decoration: none;
            font-weight: 500;
        }}

        .holder-link:hover {{
            text-decoration: underline;
            color: #79b8ff;
        }}

        .username-link {{
            color: #8b949e;
            text-decoration: none;
        }}

        .username-link:hover {{
            text-decoration: underline;
        }}

        .username {{
            color: #8b949e;
            font-size: 12px;
        }}

        /* Charts Section */
        .charts-section {{
            background: #080c10;
            padding: 24px 32px;
        }}

        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(700px, 1fr));
            gap: 20px;
            margin-top: 16px;
        }}

        .chart-card {{
            background: #0d1117;
            border-radius: 6px;
            padding: 16px;
            border: 1px solid #21262d;
            transition: all 0.2s ease;
        }}

        .chart-card:hover {{
            border-color: #388bfd;
            box-shadow: 0 0 20px rgba(56, 139, 253, 0.15);
        }}

        .chart-title {{
            font-size: 12px;
            font-weight: 600;
            color: #7d8590;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            text-align: center;
        }}

        .chart-image {{
            width: 100%;
            height: auto;
            border-radius: 4px;
            display: block;
        }}

        .section-title {{
            font-size: 13px;
            font-weight: 600;
            color: #7d8590;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .section-title::after {{
            content: '';
            flex: 1;
            height: 1px;
            background: #21262d;
        }}

        footer {{
            background: #0d1117;
            padding: 16px 32px;
            text-align: center;
            font-size: 11px;
            color: #484f58;
            border-top: 1px solid #21262d;
        }}

        @media (max-width: 1200px) {{
            .outcome-groups {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="header-left">
                <div class="status-indicator"></div>
                <div>
                    <h1>{question}</h1>
                    <div class="meta">Polymarket Holder Analysis</div>
                </div>
            </div>
        </header>

        <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-value">{total_holders}</div>
            <div class="stat-label">Total Holders</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{yes_count}</div>
            <div class="stat-label">YES Holders</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{no_count}</div>
            <div class="stat-label">NO Holders</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{yes_shares:,}</div>
            <div class="stat-label">YES Shares</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{no_shares:,}</div>
            <div class="stat-label">NO Shares</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{format_pnl(yes_pnl)}</div>
            <div class="stat-label">YES Total PnL</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{format_pnl(no_pnl)}</div>
            <div class="stat-label">NO Total PnL</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{format_pnl(combined_pnl)}</div>
            <div class="stat-label">Combined PnL</div>
        </div>
    </div>


<div class="outcome-groups">
    <div class="outcome-group group-yes">
        <div class="group-header">
            <div class="group-indicator"></div>
            <div class="group-title">YES Outcome</div>
        </div>
        <table>
            <thead>
                <tr>
                    <th>Holder</th>
                    <th>Shares</th>
                    <th>PnL</th>
                    <th>Username</th>
                </tr>
            </thead>
            <tbody>
                {yes_rows}
            </tbody>
        </table>
        <div class="group-summary">
            <div class="summary-item">
                <span class="summary-label">Total Shares</span>
                <span class="summary-value summary-shares">{yes_shares:,}</span>
            </div>
            <div class="summary-item">
                <span class="summary-label">Total PnL</span>
                <span class="summary-value {'summary-pnl-positive' if yes_pnl >= 0 else 'summary-pnl-negative'}">{format_pnl(yes_pnl)}</span>
            </div>
        </div>
    </div>

    <div class="outcome-group group-no">
        <div class="group-header">
            <div class="group-indicator"></div>
            <div class="group-title">NO Outcome</div>
        </div>
        <table>
            <thead>
                <tr>
                    <th>Holder</th>
                    <th>Shares</th>
                    <th>PnL</th>
                    <th>Username</th>
                </tr>
            </thead>
            <tbody>
                {no_rows}
            </tbody>
        </table>
        <div class="group-summary">
            <div class="summary-item">
                <span class="summary-label">Total Shares</span>
                <span class="summary-value summary-shares">{no_shares:,}</span>
            </div>
            <div class="summary-item">
                <span class="summary-label">Total PnL</span>
                <span class="summary-value {'summary-pnl-positive' if no_pnl >= 0 else 'summary-pnl-negative'}">{format_pnl(no_pnl)}</span>
            </div>
        </div>
    </div>
</div>

        {charts_html}

        <footer>
            Data from Polymarket | Generated by Polyclaudescrapep
        </footer>
    </div>
</body>
</html>'''


def _build_charts_section(charts: Dict, template: str) -> str:
    """Build HTML section for embedded charts."""
    if not charts:
        return ""

    chart_cards = []
    for chart_name, chart_data in charts.items():
        if chart_data:
            chart_title = chart_name.replace('_', ' ').title()
            chart_cards.append(f'''
                <div class="chart-card">
                    <div class="chart-title">{chart_title}</div>
                    <img src="data:image/png;base64,{chart_data}" alt="{chart_name}" class="chart-image">
                </div>
            ''')

    charts_html = ''.join(chart_cards)

    if template == "minimal":
        return f'''
        <div class="section">
            <div class="section-title">📊 Visualizations</div>
            <div class="charts-grid">{charts_html}</div>
        </div>
        '''
    else:  # dark, interactive, dashboard
        return f'''
        <div class="charts-section">
            <div class="section-title">Charts</div>
            <div class="charts-grid">{charts_html}</div>
        </div>
        '''
