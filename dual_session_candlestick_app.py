import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(page_title="Dual Session Candlestick Indicator", layout="wide")

st.title("Dual-Layer Composite Candlestick Indicator")
st.caption("Visualizing Regular Trading Hours (RTH) vs. After-Hours / Overnight Sessions")

# --- Sidebar Controls ---
st.sidebar.header("Chart Settings")

# 1. Ticker Selection (Standard Presets + Custom Symbol)
preset_tickers = ["NVDA", "AAPL", "SPY", "QQQ", "TSLA", "MSFT", "BTC-USD", "Custom..."]
selected_preset = st.sidebar.selectbox("Select Symbol / Ticker", preset_tickers, index=0)

if selected_preset == "Custom...":
    ticker = st.sidebar.text_input("Enter Ticker Symbol (e.g., AMZN, ETH-USD)", value="AMZN")
else:
    ticker = selected_preset

# 2. Lookback Days
days = st.sidebar.slider("Lookback Days", min_value=5, max_value=60, value=20)

# 3. Theme Toggle (Light / Dark Mode)
theme_mode = st.sidebar.radio("Theme Mode", ["Dark Mode", "Light Mode"], index=0)

# 4. View Mode (Dual Panel like Reference Image vs Composite Only)
chart_layout = st.sidebar.radio("Chart Layout", ["Dual Panel (Standard + Composite)", "Composite Only"], index=0)


# --- Theme Configuration ---
if theme_mode == "Dark Mode":
    plotly_template = "plotly_dark"
    bg_color = "#111b27"
    grid_color = "rgba(255, 255, 255, 0.08)"
    rth_bull_fill = "rgba(38, 166, 154, 0.45)"
    rth_bull_line = "#26a69a"
    rth_bear_fill = "rgba(239, 83, 80, 0.45)"
    rth_bear_line = "#ef5350"
    ext_fill = "rgba(0, 255, 255, 0.20)"
    ext_line = "#00ffff"
    text_color = "#ffffff"
else:
    plotly_template = "plotly_white"
    bg_color = "#ffffff"
    grid_color = "rgba(0, 0, 0, 0.08)"
    rth_bull_fill = "rgba(14, 159, 110, 0.35)"
    rth_bull_line = "#0e9f6e"
    rth_bear_fill = "rgba(224, 36, 36, 0.35)"
    rth_bear_line = "#e02424"
    ext_fill = "rgba(3, 105, 161, 0.25)"
    ext_line = "#0284c7"
    text_color = "#1f2937"


# --- Data Fetching ---
@st.cache_data(ttl=300)
def load_data(symbol, lookback):
    df = yf.download(symbol, period=f"{lookback}d", interval="15m", prepost=True, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if not df.empty and df.index.tz is not None:
        df.index = df.index.tz_convert("America/New_York")
    return df

with st.spinner(f"Fetching intraday data for {ticker}..."):
    df = load_data(ticker.strip().upper(), days)

if df.empty:
    st.error(f"No data returned for ticker '{ticker}'. Please verify the symbol.")
    st.stop()


# --- Data Tagging ---
df["Time"] = df.index.time
rth_start = pd.to_datetime("09:30").time()
rth_end = pd.to_datetime("16:00").time()

df["Is_RTH"] = (df["Time"] >= rth_start) & (df["Time"] < rth_end)
# Group overnight session with the trading day it leads into
df["Session_Date"] = (df.index - pd.Timedelta(hours=16)).date

dates = sorted(df["Session_Date"].unique())

# Aggregate Daily Standard Candlesticks for Top Panel
daily_agg = df.groupby("Session_Date").agg(
    Open=("Open", "first"),
    High=("High", "max"),
    Low=("Low", "min"),
    Close=("Close", "last")
).reset_index()


# --- Figure Construction ---
if chart_layout.startswith("Dual Panel"):
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        subplot_titles=[f"{ticker.upper()} Standard Daily Candlesticks (Top Panel)", f"{ticker.upper()} Dual-Layer Composite Session (Bottom Panel)"]
    )
    comp_row = 2
else:
    fig = go.Figure()
    comp_row = 1

# 1. Add Standard Candlesticks (if Dual Panel)
if chart_layout.startswith("Dual Panel"):
    fig.add_trace(go.Candlestick(
        x=list(range(len(dates))),
        open=daily_agg["Open"],
        high=daily_agg["High"],
        low=daily_agg["Low"],
        close=daily_agg["Close"],
        name="Standard Daily",
        increasing_line_color=rth_bull_line,
        decreasing_line_color=rth_bear_line
    ), row=1, col=1)

# 2. Build Composite Layer Shapes
for i, d in enumerate(dates):
    day_df = df[df["Session_Date"] == d]
    rth_df = day_df[day_df["Is_RTH"]]
    ext_df = day_df[~day_df["Is_RTH"]]

    # Layer 1: Regular Trading Hours (RTH) - Wide Box & Solid Wick
    if not rth_df.empty:
        r_open, r_close = rth_df["Open"].iloc[0], rth_df["Close"].iloc[-1]
        r_high, r_low = rth_df["High"].max(), rth_df["Low"].min()
        is_bull = r_close >= r_open
        fill_col = rth_bull_fill if is_bull else rth_bear_fill
        line_col = rth_bull_line if is_bull else rth_bear_line

        # RTH Wick
        fig.add_shape(type="line", x0=i, x1=i, y0=r_low, y1=r_high,
                      line=dict(color=line_col, width=2),
                      row=comp_row, col=1)
        # RTH Body
        fig.add_shape(type="rect", x0=i - 0.35, x1=i + 0.35,
                      y0=min(r_open, r_close), y1=max(r_open, r_close),
                      fillcolor=fill_col, line=dict(color=line_col, width=1.5),
                      row=comp_row, col=1)

    # Layer 2: After-Hours / Extended Session - Narrow Box & Dotted Wick
    if not ext_df.empty:
        e_open, e_close = ext_df["Open"].iloc[0], ext_df["Close"].iloc[-1]
        e_high, e_low = ext_df["High"].max(), ext_df["Low"].min()

        # Extended Wick
        fig.add_shape(type="line", x0=i, x1=i, y0=e_low, y1=e_high,
                      line=dict(color=ext_line, width=2, dash="dot"),
                      row=comp_row, col=1)
        # Extended Body
        fig.add_shape(type="rect", x0=i - 0.15, x1=i + 0.15,
                      y0=min(e_open, e_close), y1=max(e_open, e_close),
                      fillcolor=ext_fill, line=dict(color=ext_line, width=2, dash="dash"),
                      row=comp_row, col=1)

# Hover & Axis anchor trace for composite panel
fig.add_trace(go.Scatter(
    x=list(range(len(dates))),
    y=daily_agg["High"],
    mode="markers",
    marker=dict(opacity=0),
    text=[f"Date: {d}<br>Session High: ${h:,.2f}<br>Session Low: ${l:,.2f}"
          for d, h, l in zip(daily_agg["Session_Date"], daily_agg["High"], daily_agg["Low"])],
    hoverinfo="text",
    showlegend=False
), row=comp_row, col=1)


# Layout Formatting
layout_kwargs = dict(
    template=plotly_template,
    height=750 if chart_layout.startswith("Dual Panel") else 600,
    showlegend=False,
    margin=dict(l=40, r=40, t=50, b=40),
    paper_bgcolor=bg_color,
    plot_bgcolor=bg_color
)

fig.update_layout(**layout_kwargs)

# Set X-axis tick labels to show actual dates
fig.update_xaxes(
    tickmode="array",
    tickvals=list(range(len(dates))),
    ticktext=[str(d) for d in dates],
    showgrid=True,
    gridcolor=grid_color
)
fig.update_yaxes(title_text="Price (USD)", showgrid=True, gridcolor=grid_color)

# Display chart in Streamlit
st.plotly_chart(fig, use_container_width=True)

# --- Legend Guide (Matching Reference Image) ---
with st.expander("ℹ️ How to Read the Dual-Layer Candlestick Chart", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **🟩 / 🟥 Wide Outer Body (Regular US Hours - RTH):**
        - **Hours:** 09:30 AM – 04:00 PM Eastern Time
        - **Meaning:** Represents main liquidity daytime trading.
        - **Green:** Bullish RTH session close > open.
        - **Red:** Bearish RTH session close < open.
        """)
    with col2:
        st.markdown(f"""
        **🟦 Narrow Cyan/Blue Box & Dotted Wick (After-Hours / Overnight):**
        - **Hours:** 04:00 PM – 09:30 AM Eastern Time
        - **Meaning:** Represents overnight extended liquidity.
        - **Foreground Layer:** Overlaid directly on top of the RTH body for easy visual comparison of day vs. night shifts.
        """)
