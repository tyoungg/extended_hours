import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(page_title="Dual Session Candlestick Indicator", layout="wide")

# --- Top Header & Theme Switch ---
col_title, col_toggle = st.columns([3.5, 1], vertical_alignment="center")

with col_toggle:
    theme_choice = st.radio(
        "Select Theme",
        options=["🌙 Dark", "☀️ Light"],
        index=0,
        horizontal=True,
        label_visibility="collapsed"
    )
    theme_mode = "Dark Mode" if "🌙" in theme_choice else "Light Mode"

with col_title:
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

# 3. View Mode (Dual Panel vs Composite Only)
chart_layout = st.sidebar.radio("Chart Layout", ["Dual Panel (Standard + Composite)", "Composite Only"], index=0)


# --- Theme & Color Palette Configuration ---
if theme_mode == "Dark Mode":
    plotly_template = "plotly_dark"
    bg_color = "#111b27"
    grid_color = "rgba(255, 255, 255, 0.1)"
    text_color = "#ffffff"
    hover_bg = "#1e293b"
    hover_border = "#38bdf8"
    # RTH Colors (Background Layer)
    rth_bull_fill = "rgba(38, 166, 154, 0.45)"
    rth_bull_line = "#26a69a"
    rth_bear_fill = "rgba(239, 83, 80, 0.45)"
    rth_bear_line = "#ef5350"
    # After-Hours Colors (Foreground Layer)
    ext_fill = "rgba(0, 255, 255, 0.25)"
    ext_line = "#00ffff"
else:
    plotly_template = "plotly_white"
    bg_color = "#ffffff"
    grid_color = "rgba(0, 0, 0, 0.1)"
    text_color = "#1f2937"
    hover_bg = "#f8fafc"
    hover_border = "#0284c7"
    # RTH Colors (Background Layer)
    rth_bull_fill = "rgba(14, 159, 110, 0.35)"
    rth_bull_line = "#0e9f6e"
    rth_bear_fill = "rgba(224, 36, 36, 0.35)"
    rth_bear_line = "#e02424"
    # After-Hours Colors (Foreground Layer)
    ext_fill = "rgba(3, 105, 161, 0.25)"
    ext_line = "#0284c7"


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


# --- Data Tagging & Session Aggregation ---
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

# Calculate global Y-axis range to prevent shape scaling overlap
overall_low = float(df["Low"].min())
overall_high = float(df["High"].max())
y_padding = (overall_high - overall_low) * 0.05
y_range = [overall_low - y_padding, overall_high + y_padding]


# --- Build Rich Session Tooltips ---
hover_texts = []
for d in dates:
    day_df = df[df["Session_Date"] == d]
    rth_df = day_df[day_df["Is_RTH"]]
    ext_df = day_df[~day_df["Is_RTH"]]
    
    t_lines = [f"<b style='font-size:14px;'>📅 Date: {d}</b>"]
    
    # 1. RTH Details
    if not rth_df.empty:
        r_open = float(rth_df["Open"].iloc[0])
        r_close = float(rth_df["Close"].iloc[-1])
        r_high = float(rth_df["High"].max())
        r_low = float(rth_df["Low"].min())
        r_change = r_close - r_open
        r_pct = (r_change / r_open * 100) if r_open != 0 else 0
        r_color = "#26a69a" if r_change >= 0 else "#ef5350"
        r_sign = "+" if r_change >= 0 else ""
        r_badge = "🟢 BULLISH" if r_change >= 0 else "🔴 BEARISH"
        
        t_lines.append(f"<b style='color:{r_color};'>☀️ REGULAR HOURS (09:30 - 16:00 ET)</b> [{r_badge}]")
        t_lines.append(f"  • Open: <b>${r_open:,.2f}</b> | Close: <b>${r_close:,.2f}</b>")
        t_lines.append(f"  • High: <b>${r_high:,.2f}</b> | Low: <b>${r_low:,.2f}</b>")
        t_lines.append(f"  • RTH Return: <b style='color:{r_color};'>{r_sign}${r_change:,.2f} ({r_sign}{r_pct:.2f}%)</b>")
    else:
        t_lines.append("<b>☀️ REGULAR HOURS:</b> No Daytime Session Data")
        
    t_lines.append("──────────────────────────────────")
    
    # 2. After-Hours / Overnight Details
    if not ext_df.empty:
        e_open = float(ext_df["Open"].iloc[0])
        e_close = float(ext_df["Close"].iloc[-1])
        e_high = float(ext_df["High"].max())
        e_low = float(ext_df["Low"].min())
        e_change = e_close - e_open
        e_pct = (e_change / e_open * 100) if e_open != 0 else 0
        e_color = "#38bdf8" if e_change >= 0 else "#f43f5e"
        e_sign = "+" if e_change >= 0 else ""
        e_badge = "📈 BULLISH" if e_change >= 0 else "📉 BEARISH"
        
        t_lines.append(f"<b style='color:{e_color};'>🌙 AFTER-HOURS / OVERNIGHT (16:00 - 09:30 ET)</b> [{e_badge}]")
        t_lines.append(f"  • Open: <b>${e_open:,.2f}</b> | Close: <b>${e_close:,.2f}</b>")
        t_lines.append(f"  • High: <b>${e_high:,.2f}</b> | Low: <b>${e_low:,.2f}</b>")
        t_lines.append(f"  • EXT Return: <b style='color:{e_color};'>{e_sign}${e_change:,.2f} ({e_sign}{e_pct:.2f}%)</b>")
    else:
        t_lines.append("<b>🌙 AFTER-HOURS:</b> No Extended Session Data")
        
    # --- 3. Overall Day Summary (Remarked Out per User Request) ---
    # t_lines.append("──────────────────────────────────")
    # day_high = float(day_df["High"].max())
    # day_low = float(day_df["Low"].min())
    # day_spread = day_high - day_low
    # t_lines.append(f"<b>📊 COMBINED SESSION TOTALS</b>")
    # t_lines.append(f"  • Session High: <b>${day_high:,.2f}</b> | Session Low: <b>${day_low:,.2f}</b>")
    # t_lines.append(f"  • Max Intraday Spread: <b>${day_spread:,.2f}</b>")
    
    hover_texts.append("<br>".join(t_lines))


# --- Figure Construction ---
is_dual = chart_layout.startswith("Dual Panel")

if is_dual:
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.12,
        subplot_titles=[
            f"{ticker.upper()} Standard Daily Candlesticks",
            f"{ticker.upper()} Dual-Layer Composite Session (RTH vs After-Hours)"
        ]
    )
    comp_row = 2
else:
    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=[f"{ticker.upper()} Dual-Layer Composite Session (RTH vs After-Hours)"]
    )
    comp_row = 1

# 1. Add Standard Candlesticks to Top Panel (if Dual Panel mode)
if is_dual:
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

# 2. Add Composite Session Shapes to Bottom Panel
for i, d in enumerate(dates):
    day_df = df[df["Session_Date"] == d]
    rth_df = day_df[day_df["Is_RTH"]]
    ext_df = day_df[~day_df["Is_RTH"]]

    # Layer 1 (Background): Regular Trading Hours (RTH) - Wide Box & Solid Wick
    if not rth_df.empty:
        r_open, r_close = float(rth_df["Open"].iloc[0]), float(rth_df["Close"].iloc[-1])
        r_high, r_low = float(rth_df["High"].max()), float(rth_df["Low"].min())
        is_bull = r_close >= r_open
        fill_col = rth_bull_fill if is_bull else rth_bear_fill
        line_col = rth_bull_line if is_bull else rth_bear_line

        # RTH Wick
        fig.add_shape(type="line", x0=i, x1=i, y0=r_low, y1=r_high,
                      line=dict(color=line_col, width=2),
                      row=comp_row, col=1)
        # RTH Body (Wide)
        fig.add_shape(type="rect", x0=i - 0.35, x1=i + 0.35,
                      y0=min(r_open, r_close), y1=max(r_open, r_close),
                      fillcolor=fill_col, line=dict(color=line_col, width=1.5),
                      row=comp_row, col=1)

    # Layer 2 (Foreground): After-Hours / Overnight - Narrow Box & Dotted Wick
    if not ext_df.empty:
        e_open, e_close = float(ext_df["Open"].iloc[0]), float(ext_df["Close"].iloc[-1])
        e_high, e_low = float(ext_df["High"].max()), float(ext_df["Low"].min())

        # Extended Wick
        fig.add_shape(type="line", x0=i, x1=i, y0=e_low, y1=e_high,
                      line=dict(color=ext_line, width=2, dash="dot"),
                      row=comp_row, col=1)
        # Extended Body (Narrow)
        fig.add_shape(type="rect", x0=i - 0.15, x1=i + 0.15,
                      y0=min(e_open, e_close), y1=max(e_open, e_close),
                      fillcolor=ext_fill, line=dict(color=ext_line, width=2, dash="dash"),
                      row=comp_row, col=1)

# Rich Hover Trace across composite panel
fig.add_trace(go.Scatter(
    x=list(range(len(dates))),
    y=daily_agg["High"],
    mode="markers",
    marker=dict(size=14, opacity=0),
    text=hover_texts,
    hoverinfo="text",
    hoverlabel=dict(
        bgcolor=hover_bg,
        bordercolor=hover_border,
        font=dict(size=12, family="monospace", color=text_color),
        align="left"
    ),
    showlegend=False
), row=comp_row, col=1)

# If dual panel, also add hover text to top panel for seamless hover experience
if is_dual:
    fig.add_trace(go.Scatter(
        x=list(range(len(dates))),
        y=daily_agg["High"],
        mode="markers",
        marker=dict(size=14, opacity=0),
        text=hover_texts,
        hoverinfo="text",
        hoverlabel=dict(
            bgcolor=hover_bg,
            bordercolor=hover_border,
            font=dict(size=12, family="monospace", color=text_color),
            align="left"
        ),
        showlegend=False
    ), row=1, col=1)


# --- Layout & Axis Formatting ---
fig.update_layout(
    template=plotly_template,
    height=780 if is_dual else 580,
    showlegend=False,
    xaxis_rangeslider_visible=False,
    margin=dict(l=50, r=40, t=60, b=80),
    paper_bgcolor=bg_color,
    plot_bgcolor=bg_color,
    font=dict(color=text_color)
)

# Apply explicit Y-axis ranges
if is_dual:
    fig.update_yaxes(title_text="Price (USD)", range=y_range, showgrid=True, gridcolor=grid_color, row=1, col=1)
    fig.update_yaxes(title_text="Price (USD)", range=y_range, showgrid=True, gridcolor=grid_color, row=2, col=1)
else:
    fig.update_yaxes(title_text="Price (USD)", range=y_range, showgrid=True, gridcolor=grid_color, row=1, col=1)

# Apply explicit X-axis date tick formatting
fig.update_xaxes(
    tickmode="array",
    tickvals=list(range(len(dates))),
    ticktext=[str(d) for d in dates],
    tickangle=-45,
    showticklabels=True,
    tickfont=dict(color=text_color, size=11),
    range=[-0.5, len(dates) - 0.5],
    showgrid=True,
    gridcolor=grid_color,
    row=comp_row, col=1
)

# Display chart in Streamlit
st.plotly_chart(fig, use_container_width=True)

# --- Legend Guide ---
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
