import requests
import pandas as pd

API_KEY = "YOUR_API_KEY"

def get_stock_data(symbol):
    url = "https://www.alphavantage.co/query"

    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "apikey": API_KEY,
        "outputsize": "compact"
    }

    response = requests.get(url, params=params)
    data = response.json()

    stock_data = data["Time Series (Daily)"]

    df = pd.DataFrame(stock_data).T

    df.columns = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    df = df.astype(float)
    df.index = pd.to_datetime(df.index)

    return df.sort_index()