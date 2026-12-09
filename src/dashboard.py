"""MarketPulse Dash dashboard (TD11)."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dash import Dash, Input, Output, dcc, html
import plotly.graph_objects as go

THEMES = {
    "dark": {
        "background": "#0f172a",
        "card": "#1e293b",
        "text": "#e2e8f0",
        "muted": "#94a3b8",
        "border": "#334155",
        "instrument": "#38bdf8",
        "benchmark": "#f43f5e",
        "positive": "#22c55e",
        "negative": "#f43f5e",
        "template": "plotly_dark",
        "button_label": "Light Mode",
    },
    "light": {
        "background": "#f8fafc",
        "card": "#ffffff",
        "text": "#0f172a",
        "muted": "#475569",
        "border": "#cbd5e1",
        "instrument": "#0284c7",
        "benchmark": "#e11d48",
        "positive": "#15803d",
        "negative": "#be123c",
        "template": "plotly_white",
        "button_label": "Dark Mode",
    },
}


def theme_from_clicks(n_clicks):
    """Odd number of clicks -> dark, even -> light (starts dark with n_clicks=1)."""
    return "dark" if (n_clicks or 0) % 2 == 1 else "light"


def create_base_100_figure(snapshot, theme, show_benchmark=True):
    colors = THEMES[theme]
    instrument_rows = snapshot["instrument_base_100"]
    benchmark_rows = snapshot["benchmark_base_100"]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[row["date"] for row in instrument_rows],
            y=[row["value"] for row in instrument_rows],
            name=snapshot["instrument"],
            mode="lines",
            line={"color": colors["instrument"], "width": 3},
        )
    )
    if show_benchmark:
        fig.add_trace(
            go.Scatter(
                x=[row["date"] for row in benchmark_rows],
                y=[row["value"] for row in benchmark_rows],
                name=snapshot["benchmark"],
                mode="lines",
                line={"color": colors["benchmark"], "width": 3},
            )
        )
    fig.add_hline(y=100, line_dash="dot", line_color=colors["muted"])
    fig.update_layout(
        title="Base 100 comparison",
        template=colors["template"],
        paper_bgcolor=colors["card"],
        plot_bgcolor=colors["card"],
        font={"color": colors["text"]},
        margin={"l": 40, "r": 20, "t": 50, "b": 40},
        legend={"orientation": "h", "x": 1, "xanchor": "right", "y": 1.02, "yanchor": "bottom"},
    )
    fig.update_xaxes(type="category")
    return fig


def card_style(colors):
    return {
        "background": colors["card"],
        "border": f"1px solid {colors['border']}",
        "borderRadius": "12px",
        "padding": "16px",
        "flex": "1",
        "minWidth": "200px",
    }


def kpi_card(label, value, value_color, colors):
    return html.Div(
        [
            html.Div(label, style={"color": colors["muted"], "fontSize": "14px"}),
            html.Div(value, style={"color": value_color, "fontSize": "24px", "fontWeight": "bold"}),
        ],
        style=card_style(colors),
    )


def render_header(snapshot, theme):
    colors = THEMES[theme]
    return html.Div(
        f"MarketPulse | {snapshot['provider']} | {snapshot['period']} | {snapshot['interval']}",
        style={"color": colors["text"], "fontSize": "22px", "fontWeight": "bold"},
    )


def render_kpis(snapshot, theme):
    colors = THEMES[theme]
    relative = snapshot["relative_performance"]
    series = snapshot["instrument_base_100"]
    relative_color = colors["positive"] if relative >= 0 else colors["negative"]
    return html.Div(
        [
            kpi_card(snapshot["instrument"], f"{snapshot['instrument_return']:+.2f} %", colors["instrument"], colors),
            kpi_card(snapshot["benchmark"], f"{snapshot['benchmark_return']:+.2f} %", colors["benchmark"], colors),
            kpi_card("Relative performance", f"{relative:+.2f} pts", relative_color, colors),
            kpi_card(
                "Observed period",
                f"{len(series)} dates · {series[0]['date']} → {series[-1]['date']}",
                colors["text"],
                colors,
            ),
        ],
        style={"display": "flex", "gap": "12px", "flexWrap": "wrap"},
    )

def load_default_snapshot():
    """Build the snapshot from the configured instruments and the project data."""
    from src.main import build_market_snapshot, filter_prices, load_instruments, load_prices

    instruments = load_instruments()
    prices = load_prices()
    instrument = instruments["instrument"]
    benchmark = instruments["benchmark"]
    return build_market_snapshot(
        filter_prices(prices, instrument["ticker"]),
        filter_prices(prices, benchmark["ticker"]),
        instrument_ticker=instrument["ticker"],
        benchmark_ticker=benchmark["ticker"],
    )

def create_app(snapshot=None):
    if snapshot is None:
        snapshot = load_default_snapshot()

    app = Dash(__name__)
    app.title = "MarketPulse"
    app.layout = html.Div(
        id="page",
        children=[
            html.Div(id="header-container"),
            html.Div(
                [
                    html.Button("Light Mode", id="theme-toggle-btn", n_clicks=1),
                    dcc.Checklist(
                        id="visible-series",
                        options=[{"label": " Benchmark", "value": "benchmark"}],
                        value=["benchmark"],
                        inline=True,
                    ),
                ],
                style={"display": "flex", "gap": "16px", "alignItems": "center"},
            ),
            html.Div(id="kpi-container"),
            dcc.Graph(id="base-100-graph"),
        ],
    )

    @app.callback(
        Output("page", "style"),
        Output("header-container", "children"),
        Output("kpi-container", "children"),
        Output("base-100-graph", "figure"),
        Output("theme-toggle-btn", "children"),
        Output("theme-toggle-btn", "style"),
        Output("visible-series", "labelStyle"),
        Input("theme-toggle-btn", "n_clicks"),
        Input("visible-series", "value"),
    )
    def update_view(n_clicks, selected_values):
        theme = theme_from_clicks(n_clicks)
        colors = THEMES[theme]
        show_benchmark = "benchmark" in (selected_values or [])
        page_style = {
            "background": colors["background"],
            "minHeight": "100vh",
            "padding": "24px",
            "fontFamily": "sans-serif",
            "display": "flex",
            "flexDirection": "column",
            "gap": "16px",
        }
        button_style = {
            "background": colors["card"],
            "color": colors["text"],
            "border": f"1px solid {colors['border']}",
            "borderRadius": "8px",
            "padding": "8px 14px",
            "cursor": "pointer",
        }
        return (
            page_style,
            render_header(snapshot, theme),
            render_kpis(snapshot, theme),
            create_base_100_figure(snapshot, theme, show_benchmark),
            colors["button_label"],
            button_style,
            {"color": colors["text"]},
        )

    return app


def main():
    app = create_app()
    app.run(debug=False, port=8050)


if __name__ == "__main__":
    main()