import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
from datetime import datetime

from indicators import calculate_rsi

# ----------------------------
# PAGE CONFIG
# ----------------------------
st.set_page_config(
    page_title="Real-Time Stock Dashboard",
    layout="wide"
)

# ----------------------------
# AUTO REFRESH
# ----------------------------
st_autorefresh(
    interval=30000,
    key="market_refresh"
)

# ----------------------------
# SIDEBAR
# ----------------------------
st.sidebar.title("📊 Stock Market Control Panel")

stocks = {
    "Apple": "AAPL",
    "Tesla": "TSLA",
    "Microsoft": "MSFT",
    "Google": "GOOGL",
    "Infosys": "INFY",
    "TCS": "TCS.NS"
}

selected_company = st.sidebar.selectbox(
    "Select Company",
    list(stocks.keys())
)

ticker = stocks[selected_company]

investment = st.sidebar.number_input(
    "Investment Amount (₹)",
    min_value=1000,
    value=10000,
    step=1000
)

st.sidebar.markdown("---")

current_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
st.sidebar.info(f"🕒 {current_time}")

# ----------------------------
# DOWNLOAD DATA
# ----------------------------
@st.cache_data
def load_stock_data(ticker: str) -> pd.DataFrame:
    df = yf.download(
        ticker,
        period="6mo",
        interval="1d",
        progress=False,
        auto_adjust=False
    )

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    return df

try:
    data = load_stock_data(ticker)
except Exception as e:
    st.error(f"Error downloading stock data: {e}")
    st.stop()

# ----------------------------
# TITLE
# ----------------------------
st.title("📈 Real-Time Stock Market Dashboard")
st.subheader(f"{selected_company} ({ticker})")

if data.empty:
    st.error("Unable to fetch stock data.")
    st.stop()

latest = data.iloc[-1]
try:
    open_price = float(latest["Open"])
    close_price = float(latest["Close"])
    high_price = float(latest["High"])
    low_price = float(latest["Low"])
except Exception:
    open_price = latest["Open"].item()
    close_price = latest["Close"].item()
    high_price = latest["High"].item()
    low_price = latest["Low"].item()

# ----------------------------
# METRICS
# ----------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Open", f"{open_price:.2f}")
col2.metric("Close", f"{close_price:.2f}")
col3.metric("High", f"{high_price:.2f}")
col4.metric("Low", f"{low_price:.2f}")

st.markdown("---")

# ----------------------------
# PORTFOLIO VALUE
# ----------------------------
shares = investment / close_price
portfolio_value = shares * close_price
st.metric("💰 Portfolio Value", f"₹ {portfolio_value:,.2f}")

st.markdown("---")

# ----------------------------
# CANDLESTICK CHART
# ----------------------------
st.subheader("📊 Candlestick Chart")
fig = go.Figure(
    data=[
        go.Candlestick(
            x=data.index,
            open=data["Open"],
            high=data["High"],
            low=data["Low"],
            close=data["Close"]
        )
    ]
)

fig.update_layout(
    height=600,
    xaxis_title="Date",
    yaxis_title="Price"
)
fig.update_xaxes(rangeslider_visible=False)

st.plotly_chart(fig, width="stretch")

# ----------------------------
# RSI
# ----------------------------
data["RSI"] = calculate_rsi(data)
left, right = st.columns(2)
with left:
    st.subheader("📉 RSI Indicator")
    st.line_chart(data["RSI"])
with right:
    st.subheader("📦 Trading Volume")
    st.bar_chart(data["Volume"])

# ----------------------------
# RECENT DATA
# ----------------------------
st.subheader("📋 Recent Market Data")
st.dataframe(data.tail(20), width="stretch")
