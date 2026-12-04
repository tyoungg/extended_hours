# 📈 Dual-Layer Composite Candlestick Indicator

A Streamlit web application that visualizes equity and cryptocurrency price action by separating **Regular Trading Hours (RTH)** from **After-Hours / Overnight Sessions** in a unified, dual-layer composite candlestick chart.

---

## 🌟 Key Features

- **Dual-Session Layering**:
  - **Regular Trading Hours (RTH 09:30 – 16:00 ET)**: Wide outer candlestick body and solid wicks (Green for Bullish, Red for Bearish).
  - **Extended / Overnight Hours (EXT 16:00 – 09:30 ET)**: Narrow foreground box and dotted wicks (Cyan in Dark Mode, Deep Teal in Light Mode) layered directly on top of the RTH body for instant comparison.
- **Header Theme Toggle**: Easily switch between **🌙 Dark Mode** and **☀️ Light Mode** via an upper-right toggle switch with dynamic color adaptation.
- **Flexible Symbol Selection**: Select from preset major tickers (`NVDA`, `AAPL`, `SPY`, `QQQ`, `TSLA`, `MSFT`, `BTC-USD`) or type in any valid stock/crypto ticker symbol.
- **Rich Hover Tooltips**: Detailed hover cards showing session-by-session OHLC metrics, dollar return, percentage return, bullish/bearish status badges, and total intraday price spread.
- **Multiple Layout Views**: Toggle between **Dual Panel** (Standard Daily Candlesticks + Composite Chart) and **Composite Only** mode.

---

## 📊 Visual Breakdown

| Layer | Time (US Eastern) | Visual Representation | Market Context |
| :--- | :--- | :--- | :--- |
| **RTH (Regular Hours)** | 09:30 AM – 04:00 PM | Wide semi-transparent body & solid wick | Main liquidity, institutional daytime trading |
| **After-Hours / Overnight** | 04:00 PM – 09:30 AM | Narrow overlaid box & dotted wick | Extended liquidity, earnings announcements, macro news |

---

## 🚀 Quick Start Guide

### Prerequisites

Ensure you have Python 3.9+ installed on your system.

### Local Installation

1. **Download or Clone the Repository**
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the Streamlit Application**:
   ```bash
   streamlit run dual_session_candlestick_app.py
   ```

---

## ☁️ Streamlit Community Cloud Deployment

To deploy this app on Streamlit Community Cloud:

1. Push your code to your GitHub repository.
2. Log in to Streamlit Community Cloud with your GitHub account.
3. Click **New app**, select your repository, branch (`main`), and set the main file path to `dual_session_candlestick_app.py`.
4. Click **Deploy**! Streamlit Cloud automatically detects `requirements.txt` and builds your project.

---

## 📁 Repository Structure

```text
├── dual_session_candlestick_app.py   # Main Streamlit application
├── requirements.txt                  # Python dependencies
└── README.md                         # Project documentation
```

---

## 🛠️ Tech Stack

- **Streamlit** - Interactive Python web framework
- **Plotly** - Dynamic financial charts and shapes rendering
- **yfinance** - Intraday market data downloader
- **pandas** - Intraday session grouping & timestamp handling

---

## ⚠️ Disclaimer

*This application is for educational and analytical purposes only. Financial markets involve risk, and extended-hours trading carries higher volatility and wider spreads. It is not financial advice.*
