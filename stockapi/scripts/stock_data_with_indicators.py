import yfinance as yf
import pandas as pd
import numpy as np
import ta
from datetime import datetime
import json
import requests
# === Supabase Configuration ===
SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2lkb256YXBod3RtY2Z2b29oIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEc"
SUPABASE_TABLE = "stock_data_with_indicators"
SUPABASE_HEADERS = {
    "apikey": SUPABASE_API_KEY,
    "Authorization": f"Bearer {SUPABASE_API_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}
def upload_to_supabase(df, table, url, headers, chunk_size=500):
    df = df.copy()
    # Convert datetime to string format
    for col in df.select_dtypes(include=["datetime64[ns, UTC]", "datetime64[ns]"]):
        df[col] = df[col].dt.strftime('%Y-%m-%dT%H:%M:%S%z')
    # Replace NaN with None
    df = df.replace({np.nan: None})
    # Convert to list of JSON records
    data = df.to_dict(orient="records")
    if not data:
        print("⚠️ No data to upload.")
        return
    print(f"⬆️ Uploading {len(data)} rows to Supabase...")
    for i in range(0, len(data), chunk_size):
        chunk = data[i:i + chunk_size]
        try:
            payload = json.dumps(chunk)
            response = requests.post(
                f"{url}/rest/v1/{table}?on_conflict=symbol,timestamp,interval",
                headers=headers,
                data=payload
            )
            if response.status_code not in [200, 201]:
                print(f"❌ Chunk {i} failed: {response.status_code} - {response.text}")
                print(f"🔎 Sample Payload: {payload[:500]}")
            else:
                print(f"✅ Uploaded rows {i} to {i + len(chunk) - 1}")
        except Exception as e:
            print(f"❌ Exception during upload: {e}")
            
# === EV/EBITDA ===
def calculate_ev_ebitda(ticker_obj):
    info = ticker_obj.info
    try:
        market_cap = info.get('marketCap', np.nan)
        total_debt = info.get('totalDebt', 0)
        cash = info.get('totalCash', 0)
        ebitda = info.get('ebitda', np.nan)
        if pd.notnull(market_cap) and pd.notnull(ebitda) and ebitda != 0:
            ev = market_cap + total_debt - cash
            return round(ev / ebitda, 2)
        else:
            return np.nan
    except Exception as e:
        print(f"EV/EBITDA error: {e}")
        return np.nan
# === Nifty Trend ===
def calculate_nifty_trend():
    nifty = yf.Ticker("^NSEI")
    hist = nifty.history(period="6mo")
    if hist.empty:
        return np.nan
    hist['MA20'] = hist['Close'].rolling(window=20).mean()
    hist['MA50'] = hist['Close'].rolling(window=50).mean()
    latest = hist.iloc[-1]
    if latest['MA20'] > latest['MA50']:
        return 1  # Bullish
    elif latest['MA20'] < latest['MA50']:
        return -1  # Bearish
    else:
        return 0  # Neutral
# === FII/DII Trend ===
def calculate_fii_dii_trend():
    fii_net = 1450  # Replace with live value if needed
    dii_net = -850
    if fii_net > 0 and dii_net > 0:
        return 2
    elif fii_net < 0 and dii_net < 0:
        return -2
    elif fii_net > 0 and dii_net < 0:
        return 1
    elif fii_net < 0 and dii_net > 0:
        return -1
    else:
        return 0
# === Calculate Indicators ===
def calculate_indicators(df, ticker_obj):
    df = df.copy()
    df.rename(columns=lambda x: x.lower(), inplace=True)
    for col in ['open', 'high', 'low', 'close', 'volume']:
        if col not in df.columns:
            df[col] = np.nan
    df['adj_close'] = df.get('adj close', df['close'])
    # === Technical Indicators ===
    df['sma_20'] = ta.trend.sma_indicator(df['close'], window=20)
    df['ema_20'] = ta.trend.ema_indicator(df['close'], window=20)
    df['wma_20'] = df['close'].rolling(window=20).apply(lambda x: np.average(x, weights=range(1, 21)))
    ema1 = df['close'].ewm(span=20, adjust=False).mean()
    ema2 = ema1.ewm(span=20, adjust=False).mean()
    ema3 = ema2.ewm(span=20, adjust=False).mean()
    df['tema_20'] = 3 * (ema1 - ema2) + ema3
    df['macd'] = ta.trend.macd_diff(df['close'])
    df['adx'] = ta.trend.adx(df['high'], df['low'], df['close'], window=14)
    df['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
    df['ichimoku_base_line'] = ta.trend.ichimoku_base_line(df['high'], df['low'])
    df['ichimoku_conversion'] = ta.trend.ichimoku_conversion_line(df['high'], df['low'])
    df['ichimoku_a'] = ta.trend.ichimoku_a(df['high'], df['low'])
    df['ichimoku_b'] = ta.trend.ichimoku_b(df['high'], df['low'])
    df['rsi'] = ta.momentum.rsi(df['close'], window=14)
    df['stoch_k'] = ta.momentum.stoch(df['high'], df['low'], df['close'])
    df['stoch_d'] = ta.momentum.stoch_signal(df['high'], df['low'], df['close'])
    df['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'], lbp=14)
    df['roc'] = ta.momentum.roc(df['close'], window=12)
    df['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'], window=14)
    bb = ta.volatility.BollingerBands(close=df['close'], window=20, window_dev=2)
    df['bb_bbm'] = bb.bollinger_mavg()
    df['bb_bbh'] = bb.bollinger_hband()
    df['bb_bbl'] = bb.bollinger_lband()
    df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'], window=14)
    kc = ta.volatility.KeltnerChannel(high=df['high'], low=df['low'], close=df['close'], window=20)
    df['kc_hband'] = kc.keltner_channel_hband()
    df['kc_lband'] = kc.keltner_channel_lband()
    df['stddev'] = df['close'].rolling(20).std()
    df['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
    typical_price = (df['high'] + df['low'] + df['close']) / 3
    df['vwap'] = (typical_price * df['volume']).cumsum() / df['volume'].cumsum()
    df['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'], window=20)
    df['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
    df['cci'] = ta.trend.cci(df['high'], df['low'], df['close'], window=20)
    # === Pivot Points ===
    df['pivot'] = (df['high'] + df['low'] + df['close']) / 3
    df['pp_r1'] = 2 * df['pivot'] - df['low']
    df['pp_s1'] = 2 * df['pivot'] - df['high']
    df['pp_r2'] = df['pivot'] + (df['high'] - df['low'])
    df['pp_s2'] = df['pivot'] - (df['high'] - df['low'])
    # === Candlestick Patterns ===
    df['doji'] = ((abs(df['open'] - df['close']) <= ((df['high'] - df['low']) * 0.1))).astype(int)
    df['hammer'] = (((df['high'] - df['low']) > 3 * abs(df['open'] - df['close'])) &
                    ((df['close'] - df['low']) / (df['high'] - df['low']) > 0.6)).astype(int)
    bullish = (df['close'].shift(1) < df['open'].shift(1)) & (df['close'] > df['open']) & \
              (df['close'] > df['open'].shift(1)) & (df['open'] < df['close'].shift(1))
    bearish = (df['close'].shift(1) > df['open'].shift(1)) & (df['close'] < df['open']) & \
              (df['close'] < df['open'].shift(1)) & (df['open'] > df['close'].shift(1))
    df['engulfing'] = np.select([bullish, bearish], [1, -1], default=0)
    c1_open = df['open'].shift(2)
    c1_close = df['close'].shift(2)
    c2_open = df['open'].shift(1)
    c2_close = df['close'].shift(1)
    c3_open = df['open']
    c3_close = df['close']
    c2_small = abs(c2_close - c2_open) < ((df['high'].shift(1) - df['low'].shift(1)) * 0.3)
    df['morning_star'] = ((c1_close < c1_open) & c2_small & (c3_close > c3_open) &
                          (c3_close > ((c1_open + c1_close) / 2))).astype(int)
    df['evening_star'] = ((c1_close > c1_open) & c2_small & (c3_close < c3_open) &
                          (c3_close < ((c1_open + c1_close) / 2))).astype(int)
    df['three_white_soldiers'] = ((df['close'] > df['open']) &
                                  (df['close'].shift(1) > df['open'].shift(1)) &
                                  (df['close'].shift(2) > df['open'].shift(2))).astype(int)
    df['three_black_crows'] = ((df['close'] < df['open']) &
                               (df['close'].shift(1) < df['open'].shift(1)) &
                               (df['close'].shift(2) < df['open'].shift(2))).astype(int)
    # === Fundamental Ratios ===
    info = ticker_obj.info
    try:
        eps = info.get("trailingEps") or info.get("forwardEps")
        df["p_e_ratio"] = df["close"] / eps if eps and eps > 0 else np.nan
        df["eps"] = eps if eps else np.nan
    except:
        df["p_e_ratio"], df["eps"] = np.nan, np.nan
    try:
        df["p_b_ratio"] = df["close"] / info.get("bookValue") if info.get("bookValue") else np.nan
    except:
        df["p_b_ratio"] = np.nan
    try:
        dividend_yield = info.get("dividendYield")
        dividend_rate = info.get("dividendRate")
        current_price = info.get("currentPrice")
        df["dividend_yield"] = (dividend_yield * 100 if dividend_yield else
                                (dividend_rate / current_price) * 100 if dividend_rate and current_price else np.nan)
    except:
        df["dividend_yield"] = np.nan
    try:
        revenue = info.get("totalRevenue")
        market_cap = info.get("marketCap")
        df["p_s_ratio"] = market_cap / revenue if market_cap and revenue else np.nan
    except:
        df["p_s_ratio"] = np.nan
    try:
        net_income = info.get("netIncome")
        total_equity = info.get("totalStockholderEquity")
        df["roe"] = (net_income / total_equity) * 100 if net_income and total_equity else np.nan
    except:
        df["roe"] = np.nan
    try:
        operating_income = info.get("operatingIncome")
        total_assets = info.get("totalAssets")
        current_liabilities = info.get("totalCurrentLiabilities")
        capital_employed = total_assets - current_liabilities if total_assets and current_liabilities else None
        df["roce"] = (operating_income / capital_employed) * 100 if operating_income and capital_employed else np.nan
    except:
        df["roce"] = np.nan
    try:
        prev_revenue = info.get("revenuePerShare")
        df["revenue_growth"] = ((revenue - prev_revenue) / prev_revenue) * 100 if revenue and prev_revenue else np.nan
    except:
        df["revenue_growth"] = np.nan
    try:
        df["net_profit_margin"] = (net_income / revenue) * 100 if net_income and revenue else np.nan
    except:
        df["net_profit_margin"] = np.nan
    try:
        df["de_ratio"] = total_debt / total_equity if total_debt and total_equity else np.nan
    except:
        df["de_ratio"] = np.nan
    try:
        current_assets = info.get("totalCurrentAssets")
        df["current_ratio"] = current_assets / current_liabilities if current_assets and current_liabilities else np.nan
    except:
        df["current_ratio"] = np.nan
    try:
        ebit = info.get("ebit") or info.get("operatingIncome")
        interest_expense = info.get("interestExpense")
        if ebit and interest_expense and interest_expense != 0:
            df["interest_coverage_ratio"] = ebit / abs(interest_expense)
        else:
            df["interest_coverage_ratio"] = np.nan
    except:
        df["interest_coverage_ratio"] = np.nan
    df['ev_ebitda'] = calculate_ev_ebitda(ticker_obj)
    df['nifty_trend'] = calculate_nifty_trend()
    df['fii_dii_trend'] = calculate_fii_dii_trend()
    # Placeholder columns
    reserved = [
        "sectoral_index_trend", "gdp_growth", "cpi_inflation", "rbi_repo_rate",
        "corp_earnings", "put_call_ratio", "india_vix", "open_interest",
        "advance_decline_ratio", "social_sentiment", "retail_vs_institutional",
        "arima_signal", "lstm_signal", "rf_gb_prediction", "cluster_signal"
    ]
    for col in reserved:
        df[col] = np.nan
    # RL Position Sizing
    try:
        norm_adx = df['adx'] / 100
        norm_atr = df['atr'] / df['close']
        signal = (norm_adx - norm_atr).clip(lower=0)
        rsi_signal = np.where(df['rsi'] < 30, 1, np.where(df['rsi'] > 70, -1, 0))
        df['rl_position_sizing'] = (signal * rsi_signal).fillna(0).round(2)
    except:
        df['rl_position_sizing'] = np.nan
    return df


def run_stock_data_with_indicators(symbol="TCS.NS", intervals={"15m": "60d", "1d": "60d"}):
    output_csv = f"{symbol.replace('.NS','')}_stock_data_with_indicators.csv"
    final_df = pd.DataFrame()

    for interval, period in intervals.items():
        df = yf.download(tickers=symbol, interval=interval, period=period, progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        if df.empty:
            continue

        df.reset_index(inplace=True)
        dt_col = 'Date' if 'Date' in df.columns else 'Datetime'
        df[dt_col] = pd.to_datetime(df[dt_col])
        if df[dt_col].dt.tz is None:
            df[dt_col] = df[dt_col].dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata')
        else:
            df[dt_col] = df[dt_col].dt.tz_convert('Asia/Kolkata')

        df.rename(columns={dt_col: 'timestamp'}, inplace=True)

        ticker_obj = yf.Ticker(symbol)
        df = calculate_indicators(df, ticker_obj)
        df['symbol'] = symbol
        df['interval'] = interval
        final_df = pd.concat([final_df, df], ignore_index=True)

    if not final_df.empty:
        final_df.to_csv(output_csv, index=False)
        print(f"\n✅ Saved CSV: {output_csv}")
        upload_to_supabase(final_df, SUPABASE_TABLE, SUPABASE_URL, SUPABASE_HEADERS)
        return {"status": "success", "message": f"Data uploaded for {symbol}"}
    else:
        print("❌ No data available.")
        return {"status": "error", "message": "No data available for upload."}






# import yfinance as yf
# import pandas as pd
# import numpy as np
# import ta
# from datetime import datetime
# import json
# import requests

# # === Supabase Configuration ===
# SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
# SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2lkb256YXBod3RtY2Z2b29oIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEc"
# SUPABASE_TABLE = "stock_data_with_indicators"
# SUPABASE_HEADERS = {
#     "apikey": SUPABASE_API_KEY,
#     "Authorization": f"Bearer {SUPABASE_API_KEY}",
#     "Content-Type": "application/json",
#     "Prefer": "resolution=merge-duplicates"
# }

# # === Your existing functions here ===
# # upload_to_supabase(...)
# # calculate_ev_ebitda(...)
# # calculate_nifty_trend(...)
# # calculate_fii_dii_trend(...)
# # calculate_indicators(...)

# def upload_to_supabase(df, table, url, headers, chunk_size=500):
#     df = df.copy()

#     # Convert datetime to string format
#     for col in df.select_dtypes(include=["datetime64[ns, UTC]", "datetime64[ns]"]):
#         df[col] = df[col].dt.strftime('%Y-%m-%dT%H:%M:%S%z')

#     # Replace NaN with None
#     df = df.replace({np.nan: None})

#     # Convert to list of JSON records
#     data = df.to_dict(orient="records")
#     if not data:
#         print("⚠️ No data to upload.")
#         return

#     print(f"⬆️ Uploading {len(data)} rows to Supabase...")

#     for i in range(0, len(data), chunk_size):
#         chunk = data[i:i + chunk_size]
#         try:
#             payload = json.dumps(chunk)
#             response = requests.post(
#                 f"{url}/rest/v1/{table}?on_conflict=symbol,timestamp,interval",
#                 headers=headers,
#                 data=payload
#             )
#             if response.status_code not in [200, 201]:
#                 print(f"❌ Chunk {i} failed: {response.status_code} - {response.text}")
#                 print(f"🔎 Sample Payload: {payload[:500]}")
#             else:
#                 print(f"✅ Uploaded rows {i} to {i + len(chunk) - 1}")
#         except Exception as e:
#             print(f"❌ Exception during upload: {e}")

            
# # === EV/EBITDA ===
# def calculate_ev_ebitda(ticker_obj):
#     info = ticker_obj.info
#     try:
#         market_cap = info.get('marketCap', np.nan)
#         total_debt = info.get('totalDebt', 0)
#         cash = info.get('totalCash', 0)
#         ebitda = info.get('ebitda', np.nan)

#         if pd.notnull(market_cap) and pd.notnull(ebitda) and ebitda != 0:
#             ev = market_cap + total_debt - cash
#             return round(ev / ebitda, 2)
#         else:
#             return np.nan
#     except Exception as e:
#         print(f"EV/EBITDA error: {e}")
#         return np.nan

# # === Nifty Trend ===
# def calculate_nifty_trend():
#     nifty = yf.Ticker("^NSEI")
#     hist = nifty.history(period="6mo")
#     if hist.empty:
#         return np.nan
#     hist['MA20'] = hist['Close'].rolling(window=20).mean()
#     hist['MA50'] = hist['Close'].rolling(window=50).mean()
#     latest = hist.iloc[-1]
#     if latest['MA20'] > latest['MA50']:
#         return 1  # Bullish
#     elif latest['MA20'] < latest['MA50']:
#         return -1  # Bearish
#     else:
#         return 0  # Neutral

# # === FII/DII Trend ===
# def calculate_fii_dii_trend():
#     fii_net = 1450  # Replace with live value if needed
#     dii_net = -850
#     if fii_net > 0 and dii_net > 0:
#         return 2
#     elif fii_net < 0 and dii_net < 0:
#         return -2
#     elif fii_net > 0 and dii_net < 0:
#         return 1
#     elif fii_net < 0 and dii_net > 0:
#         return -1
#     else:
#         return 0

# # === Calculate Indicators ===
# def calculate_indicators(df, ticker_obj):
#     df = df.copy()
#     df.rename(columns=lambda x: x.lower(), inplace=True)
#     for col in ['open', 'high', 'low', 'close', 'volume']:
#         if col not in df.columns:
#             df[col] = np.nan
#     df['adj_close'] = df.get('adj close', df['close'])

#     # === Technical Indicators ===
#     df['sma_20'] = ta.trend.sma_indicator(df['close'], window=20)
#     df['ema_20'] = ta.trend.ema_indicator(df['close'], window=20)
#     df['wma_20'] = df['close'].rolling(window=20).apply(lambda x: np.average(x, weights=range(1, 21)))
#     ema1 = df['close'].ewm(span=20, adjust=False).mean()
#     ema2 = ema1.ewm(span=20, adjust=False).mean()
#     ema3 = ema2.ewm(span=20, adjust=False).mean()
#     df['tema_20'] = 3 * (ema1 - ema2) + ema3
#     df['macd'] = ta.trend.macd_diff(df['close'])
#     df['adx'] = ta.trend.adx(df['high'], df['low'], df['close'], window=14)
#     df['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
#     df['ichimoku_base_line'] = ta.trend.ichimoku_base_line(df['high'], df['low'])
#     df['ichimoku_conversion'] = ta.trend.ichimoku_conversion_line(df['high'], df['low'])
#     df['ichimoku_a'] = ta.trend.ichimoku_a(df['high'], df['low'])
#     df['ichimoku_b'] = ta.trend.ichimoku_b(df['high'], df['low'])
#     df['rsi'] = ta.momentum.rsi(df['close'], window=14)
#     df['stoch_k'] = ta.momentum.stoch(df['high'], df['low'], df['close'])
#     df['stoch_d'] = ta.momentum.stoch_signal(df['high'], df['low'], df['close'])
#     df['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'], lbp=14)
#     df['roc'] = ta.momentum.roc(df['close'], window=12)
#     df['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'], window=14)
#     bb = ta.volatility.BollingerBands(close=df['close'], window=20, window_dev=2)
#     df['bb_bbm'] = bb.bollinger_mavg()
#     df['bb_bbh'] = bb.bollinger_hband()
#     df['bb_bbl'] = bb.bollinger_lband()
#     df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'], window=14)
#     kc = ta.volatility.KeltnerChannel(high=df['high'], low=df['low'], close=df['close'], window=20)
#     df['kc_hband'] = kc.keltner_channel_hband()
#     df['kc_lband'] = kc.keltner_channel_lband()
#     df['stddev'] = df['close'].rolling(20).std()
#     df['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
#     typical_price = (df['high'] + df['low'] + df['close']) / 3
#     df['vwap'] = (typical_price * df['volume']).cumsum() / df['volume'].cumsum()
#     df['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'], window=20)
#     df['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
#     df['cci'] = ta.trend.cci(df['high'], df['low'], df['close'], window=20)

#     # === Pivot Points ===
#     df['pivot'] = (df['high'] + df['low'] + df['close']) / 3
#     df['pp_r1'] = 2 * df['pivot'] - df['low']
#     df['pp_s1'] = 2 * df['pivot'] - df['high']
#     df['pp_r2'] = df['pivot'] + (df['high'] - df['low'])
#     df['pp_s2'] = df['pivot'] - (df['high'] - df['low'])

#     # === Candlestick Patterns ===
#     df['doji'] = ((abs(df['open'] - df['close']) <= ((df['high'] - df['low']) * 0.1))).astype(int)
#     df['hammer'] = (((df['high'] - df['low']) > 3 * abs(df['open'] - df['close'])) &
#                     ((df['close'] - df['low']) / (df['high'] - df['low']) > 0.6)).astype(int)
#     bullish = (df['close'].shift(1) < df['open'].shift(1)) & (df['close'] > df['open']) & \
#               (df['close'] > df['open'].shift(1)) & (df['open'] < df['close'].shift(1))
#     bearish = (df['close'].shift(1) > df['open'].shift(1)) & (df['close'] < df['open']) & \
#               (df['close'] < df['open'].shift(1)) & (df['open'] > df['close'].shift(1))
#     df['engulfing'] = np.select([bullish, bearish], [1, -1], default=0)
#     c1_open = df['open'].shift(2)
#     c1_close = df['close'].shift(2)
#     c2_open = df['open'].shift(1)
#     c2_close = df['close'].shift(1)
#     c3_open = df['open']
#     c3_close = df['close']
#     c2_small = abs(c2_close - c2_open) < ((df['high'].shift(1) - df['low'].shift(1)) * 0.3)
#     df['morning_star'] = ((c1_close < c1_open) & c2_small & (c3_close > c3_open) &
#                           (c3_close > ((c1_open + c1_close) / 2))).astype(int)
#     df['evening_star'] = ((c1_close > c1_open) & c2_small & (c3_close < c3_open) &
#                           (c3_close < ((c1_open + c1_close) / 2))).astype(int)
#     df['three_white_soldiers'] = ((df['close'] > df['open']) &
#                                   (df['close'].shift(1) > df['open'].shift(1)) &
#                                   (df['close'].shift(2) > df['open'].shift(2))).astype(int)
#     df['three_black_crows'] = ((df['close'] < df['open']) &
#                                (df['close'].shift(1) < df['open'].shift(1)) &
#                                (df['close'].shift(2) < df['open'].shift(2))).astype(int)

#     # === Fundamental Ratios ===
#     info = ticker_obj.info
#     try:
#         eps = info.get("trailingEps") or info.get("forwardEps")
#         df["p_e_ratio"] = df["close"] / eps if eps and eps > 0 else np.nan
#         df["eps"] = eps if eps else np.nan
#     except:
#         df["p_e_ratio"], df["eps"] = np.nan, np.nan
#     try:
#         df["p_b_ratio"] = df["close"] / info.get("bookValue") if info.get("bookValue") else np.nan
#     except:
#         df["p_b_ratio"] = np.nan
#     try:
#         dividend_yield = info.get("dividendYield")
#         dividend_rate = info.get("dividendRate")
#         current_price = info.get("currentPrice")
#         df["dividend_yield"] = (dividend_yield * 100 if dividend_yield else
#                                 (dividend_rate / current_price) * 100 if dividend_rate and current_price else np.nan)
#     except:
#         df["dividend_yield"] = np.nan
#     try:
#         revenue = info.get("totalRevenue")
#         market_cap = info.get("marketCap")
#         df["p_s_ratio"] = market_cap / revenue if market_cap and revenue else np.nan
#     except:
#         df["p_s_ratio"] = np.nan
#     try:
#         net_income = info.get("netIncome")
#         total_equity = info.get("totalStockholderEquity")
#         df["roe"] = (net_income / total_equity) * 100 if net_income and total_equity else np.nan
#     except:
#         df["roe"] = np.nan
#     try:
#         operating_income = info.get("operatingIncome")
#         total_assets = info.get("totalAssets")
#         current_liabilities = info.get("totalCurrentLiabilities")
#         capital_employed = total_assets - current_liabilities if total_assets and current_liabilities else None
#         df["roce"] = (operating_income / capital_employed) * 100 if operating_income and capital_employed else np.nan
#     except:
#         df["roce"] = np.nan
#     try:
#         prev_revenue = info.get("revenuePerShare")
#         df["revenue_growth"] = ((revenue - prev_revenue) / prev_revenue) * 100 if revenue and prev_revenue else np.nan
#     except:
#         df["revenue_growth"] = np.nan
#     try:
#         df["net_profit_margin"] = (net_income / revenue) * 100 if net_income and revenue else np.nan
#     except:
#         df["net_profit_margin"] = np.nan
#     try:
#         df["de_ratio"] = total_debt / total_equity if total_debt and total_equity else np.nan
#     except:
#         df["de_ratio"] = np.nan
#     try:
#         current_assets = info.get("totalCurrentAssets")
#         df["current_ratio"] = current_assets / current_liabilities if current_assets and current_liabilities else np.nan
#     except:
#         df["current_ratio"] = np.nan
#     try:
#         ebit = info.get("ebit") or info.get("operatingIncome")
#         interest_expense = info.get("interestExpense")
#         if ebit and interest_expense and interest_expense != 0:
#             df["interest_coverage_ratio"] = ebit / abs(interest_expense)
#         else:
#             df["interest_coverage_ratio"] = np.nan
#     except:
#         df["interest_coverage_ratio"] = np.nan

#     df['ev_ebitda'] = calculate_ev_ebitda(ticker_obj)
#     df['nifty_trend'] = calculate_nifty_trend()
#     df['fii_dii_trend'] = calculate_fii_dii_trend()

#     # Placeholder columns
#     reserved = [
#         "sectoral_index_trend", "gdp_growth", "cpi_inflation", "rbi_repo_rate",
#         "corp_earnings", "put_call_ratio", "india_vix", "open_interest",
#         "advance_decline_ratio", "social_sentiment", "retail_vs_institutional",
#         "arima_signal", "lstm_signal", "rf_gb_prediction", "cluster_signal"
#     ]
#     for col in reserved:
#         df[col] = np.nan

#     # RL Position Sizing
#     try:
#         norm_adx = df['adx'] / 100
#         norm_atr = df['atr'] / df['close']
#         signal = (norm_adx - norm_atr).clip(lower=0)
#         rsi_signal = np.where(df['rsi'] < 30, 1, np.where(df['rsi'] > 70, -1, 0))
#         df['rl_position_sizing'] = (signal * rsi_signal).fillna(0).round(2)
#     except:
#         df['rl_position_sizing'] = np.nan

#     return df

# symbols = [
#     "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
#     "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
#     "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
# ]

# intervals = {"15m": "60d", "1d": "60d"}
# output_csv = "all_symbols_stock_data_with_indicators.csv"

# final_df = pd.DataFrame()

# for symbol in symbols:
#     print(f"\n📊 Processing {symbol}...")
#     try:
#         for interval, period in intervals.items():
#             df = yf.download(tickers=symbol, interval=interval, period=period, progress=False)
#             if isinstance(df.columns, pd.MultiIndex):
#                 df.columns = df.columns.get_level_values(0)
#             if df.empty:
#                 print(f"⚠️ No data for {symbol} - {interval}")
#                 continue

#             df.reset_index(inplace=True)
#             dt_col = 'Date' if 'Date' in df.columns else 'Datetime'
#             df[dt_col] = pd.to_datetime(df[dt_col])
#             if df[dt_col].dt.tz is None:
#                 df[dt_col] = df[dt_col].dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata')
#             else:
#                 df[dt_col] = df[dt_col].dt.tz_convert('Asia/Kolkata')
#             df.rename(columns={dt_col: 'timestamp'}, inplace=True)

#             ticker_obj = yf.Ticker(symbol)
#             df = calculate_indicators(df, ticker_obj)
#             df['symbol'] = symbol
#             df['interval'] = interval

#             final_df = pd.concat([final_df, df], ignore_index=True)

#     except Exception as e:
#         print(f"❌ Error processing {symbol}: {e}")

# # === Save and Upload ===
# if not final_df.empty:
#     final_df.to_csv(output_csv, index=False)
#     print(f"\n✅ Saved CSV: {output_csv}")
#     upload_to_supabase(final_df, SUPABASE_TABLE, SUPABASE_URL, SUPABASE_HEADERS)
# else:
#     print("❌ No data available.")


