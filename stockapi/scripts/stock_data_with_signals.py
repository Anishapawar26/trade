# import yfinance as yf
# import pandas as pd
# import numpy as np
# import ta
# from datetime import datetime
# import requests
# import warnings
# import json
# # Suppress FutureWarnings from yfinance and ta libraries
# warnings.filterwarnings("ignore", category=FutureWarning, module="yfinance")
# warnings.filterwarnings("ignore", category=FutureWarning, module="ta.trend")
# # === Supabase Configuration ===
# SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
# SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2lkb256YXBod3RtY2Z2b29oIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEc"
# SUPABASE_TABLE = "stock_data_with_signals"
# SUPABASE_HEADERS = {
#     "apikey": SUPABASE_API_KEY,
#     "Authorization": f"Bearer {SUPABASE_API_KEY}",
#     "Content-Type": "application/json",
#     "Prefer": "resolution=merge-duplicates"
# }
# # --- Utility Functions ---
# def create_signal(series, upper=None, lower=None, method='range', index=None):
#     # Convert scalar to Series if necessary
#     if np.isscalar(series) or isinstance(series, (int, float, np.number)):
#         if index is None:
#             raise ValueError("Index must be provided for scalar inputs to create_signal")
#         series = pd.Series(series, index=index)
#     if series.isna().all() or series.nunique(dropna=True) <= 1:
#         return pd.Series(["Unknown"] * len(series), index=series.index)
#     if method == 'range':
#         try:
#             return pd.qcut(series.rank(method='first'), q=3, labels=["Low", "Medium", "High"])
#         except ValueError:
#             return pd.Series(["Unknown"] * len(series), index=series.index)
#     elif method == 'cross':
#         return np.where(series > 0, "Bullish", np.where(series < 0, "Bearish", "Neutral"))
#     return pd.Series(["Unknown"] * len(series), index=series.index)
# def calculate_ev_ebitda(info):
#     try:
#         ev = info.get("enterpriseValue", np.nan)
#         ebitda = info.get("ebitda", np.nan)
#         return ev / ebitda if ev and ebitda else np.nan
#     except:
#         return np.nan
# def calculate_nifty_trend():
#     nifty = yf.Ticker("^NSEI")
#     hist = nifty.history(period="6mo")
#     if hist.empty:
#         return "Neutral"
#     ma20 = hist['Close'].rolling(20).mean().iloc[-1]
#     ma50 = hist['Close'].rolling(50).mean().iloc[-1]
#     return "Bullish" if ma20 > ma50 else "Bearish" if ma20 < ma50 else "Neutral"
# def calculate_fii_dii_trend():
#     fii_net, dii_net = 1450, -850  # Placeholder
#     if fii_net > 0 and dii_net > 0: return "Strong Bullish"
#     if fii_net < 0 and dii_net < 0: return "Strong Bearish"
#     if fii_net > 0 and dii_net < 0: return "Bullish"
#     if fii_net < 0 and dii_net > 0: return "Bearish"
#     return "Neutral"
# def get_supabase_table_schema(table_name, supabase_url, supabase_api_key):
#     headers = {
#         "apikey": supabase_api_key,
#         "Authorization": f"Bearer {supabase_api_key}",
#     }
#     response = requests.get(f"{supabase_url}/rest/v1/{table_name}?select=*&limit=1", headers=headers)
#     if response.status_code == 200:
#         sample_data = response.json()
#         if sample_data:
#             return list(sample_data[0].keys())
#     print("⚠️ Failed to fetch Supabase table schema. Falling back to minimal columns.")
#     return ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'symbol', 'interval']
#     df = df.loc[:, ~df.columns.duplicated()]
#     if 'adj' in df.columns:
#         df = df.drop(columns=['adj'])
# def upload_to_supabase(df, table_name):
#     url = f"{SUPABASE_URL}/rest/v1/{table_name}"
#     headers = {
#         "apikey": SUPABASE_API_KEY,
#         "Authorization": f"Bearer {SUPABASE_API_KEY}",
#         "Content-Type": "application/json",
#         "Prefer": "return=minimal"
#     }
#     # Remove duplicate columns
#     df = df.loc[:, ~df.columns.duplicated()]
#     # Drop unwanted column
#     if 'adj' in df.columns:
#         df = df.drop(columns=['adj'])
#     # Convert 'volume' to int where possible
#     if 'volume' in df.columns:
#         try:
#             df['volume'] = df['volume'].dropna().astype(int)
#         except Exception:
#             print("⚠️ Could not convert volume to int. Keeping as float.")
#     # Replace NaNs with None
#     df = df.replace({np.nan: None})
#     # Helper: Safely handle various types for JSON
#     def safe_json(obj):
#         if isinstance(obj, (pd.Timestamp, np.datetime64)):
#             return str(obj)
#         elif isinstance(obj, (np.float64, np.float32, np.float16)):
#             return float(obj)
#         elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
#             return int(obj)
#         elif isinstance(obj, (np.bool_, bool)):
#             return bool(obj)
#         elif pd.isna(obj) or obj is None:
#             return None
#         return str(obj)
#     chunk_size = 1000
#     total_rows = len(df)
#     for start in range(0, total_rows, chunk_size):
#         end = start + chunk_size
#         chunk = df.iloc[start:end]
#         # Drop fully empty rows
#         chunk = chunk.dropna(how='all')
#         if chunk.empty:
#             print(f"⚠️ Skipping rows {start}–{end}: all rows empty.")
#             continue
#         data = chunk.to_dict(orient="records")
#         if not data:
#             print(f"⚠️ Skipping rows {start}–{end}: empty JSON records.")
#             continue
#         # Debug logs to trace issue
#         print(f"🔄 Uploading rows {start}–{end}")
#         print("🧪 Sample row:", data[0])
#         print("🧾 Columns:", list(chunk.columns))
#         try:
#             json_data = json.dumps(data, default=safe_json)
#             response = requests.post(url, headers=headers, data=json_data)
#             if response.status_code != 201:
#                 print(f"❌ Upload failed for rows {start}–{end}: {response.status_code} – {response.text}")
#             else:
#                 print(f"✅ Uploaded rows {start}–{min(end, total_rows)}")
#         except Exception as e:
#             print(f"❌ Exception during upload of rows {start}–{end}: {str(e)}")
            
#             # --- Indicators ---
# def calculate_indicators(df, info):
#     # Initialize a dictionary to collect new columns
#     new_columns = {}
#     # Assign base columns
#     for base_col in ['open', 'high', 'low', 'close', 'adj_close', 'volume']:
#         matches = [col for col in df.columns if base_col in col]
#         if matches:
#             new_columns[base_col] = df[matches[0]]
#     if 'close' not in df.columns and 'close' not in new_columns:
#         raise ValueError(f"The 'close' column is missing from the DataFrame. Columns found: {df.columns}")
#     # Technical Indicators
#     new_columns['sma_20'] = ta.trend.sma_indicator(df['close'], 20)
#     new_columns['sma_20_signal'] = create_signal(df['close'] - new_columns['sma_20'], method='cross', index=df.index)
#     new_columns['ema_20'] = ta.trend.ema_indicator(df['close'], 20)
#     new_columns['ema_20_signal'] = create_signal(new_columns['ema_20'] - new_columns['sma_20'], method='cross', index=df.index)
#     new_columns['wma_20'] = df['close'].rolling(20).apply(lambda x: np.average(x, weights=range(1, 21)))
#     new_columns['wma_20_signal'] = create_signal(df['close'] - new_columns['wma_20'], method='cross', index=df.index)
#     tema = 3 * ta.trend.ema_indicator(df['close'], 20) - 3 * df['close'].ewm(span=20).mean() + df['close'].ewm(span=20).mean()
#     new_columns['tema_20'] = tema
#     new_columns['tema_20_signal'] = create_signal(df['close'] - new_columns['tema_20'], method='cross', index=df.index)
#     new_columns['macd'] = ta.trend.macd_diff(df['close'])
#     new_columns['macd_signal'] = create_signal(new_columns['macd'], 0.0, 0.0, method='cross', index=df.index)
#     new_columns['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
#     new_columns['adx_signal'] = create_signal(new_columns['adx'], 25, 20, index=df.index)
#     new_columns['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
#     new_columns['sar_signal'] = create_signal(df['close'] - new_columns['sar'], method='cross', index=df.index)
#     ich = ta.trend.IchimokuIndicator(df['high'], df['low'])
#     new_columns['ichimoku_base_line'] = ich.ichimoku_base_line()
#     new_columns['ichimoku_base_line_signal'] = create_signal(df['close'] - new_columns['ichimoku_base_line'], method='cross', index=df.index)
#     new_columns['ichimoku_conversion'] = ich.ichimoku_conversion_line()
#     new_columns['ichimoku_conversion_signal'] = create_signal(df['close'] - new_columns['ichimoku_conversion'], method='cross', index=df.index)
#     new_columns['ichimoku_a'] = ich.ichimoku_a()
#     new_columns['ichimoku_a_signal'] = create_signal(df['close'] - new_columns['ichimoku_a'], method='cross', index=df.index)
#     new_columns['ichimoku_b'] = ich.ichimoku_b()
#     new_columns['ichimoku_b_signal'] = create_signal(df['close'] - new_columns['ichimoku_b'], method='cross', index=df.index)
#     new_columns['rsi'] = ta.momentum.rsi(df['close'], 14)
#     new_columns['rsi_signal'] = create_signal(new_columns['rsi'], 70, 30, index=df.index)
#     stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
#     new_columns['stoch_k'] = stoch.stoch()
#     new_columns['stoch_k_signal'] = create_signal(new_columns['stoch_k'], 80, 20, index=df.index)
#     new_columns['stoch_d'] = stoch.stoch_signal()
#     new_columns['stoch_d_signal'] = create_signal(new_columns['stoch_d'], 80, 20, index=df.index)
#     new_columns['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
#     new_columns['willr_signal'] = create_signal(new_columns['willr'], -20, -80, index=df.index)
#     new_columns['roc'] = ta.momentum.roc(df['close'], 12)
#     new_columns['roc_signal'] = create_signal(new_columns['roc'], 0, 0, method='cross', index=df.index)
#     new_columns['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
#     new_columns['mfi_signal'] = create_signal(new_columns['mfi'], 80, 20, index=df.index)
#     bb = ta.volatility.BollingerBands(df['close'])
#     new_columns['bb_bbm'] = bb.bollinger_mavg()
#     new_columns['bb_bbm_signal'] = create_signal(df['close'] - new_columns['bb_bbm'], method='cross', index=df.index)
#     new_columns['bb_bbh'] = bb.bollinger_hband()
#     new_columns['bb_bbh_signal'] = create_signal(df['close'] - new_columns['bb_bbh'], method='cross', index=df.index)
#     new_columns['bb_bbl'] = bb.bollinger_lband()
#     new_columns['bb_bbl_signal'] = create_signal(df['close'] - new_columns['bb_bbl'], method='cross', index=df.index)
#     new_columns['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
#     new_columns['atr_signal'] = create_signal(new_columns['atr'], method='range', index=df.index)
#     new_columns['stddev'] = df['close'].rolling(20).std()
#     new_columns['stddev_signal'] = create_signal(new_columns['stddev'], method='range', index=df.index)
#     new_columns['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
#     new_columns['obv_signal'] = create_signal(new_columns['obv'].diff(), method='cross', index=df.index)
#     tp = (df['high'] + df['low'] + df['close']) / 3
#     new_columns['vwap'] = (tp * df['volume']).cumsum() / df['volume'].cumsum()
#     new_columns['vwap_signal'] = create_signal(df['close'] - new_columns['vwap'], method='cross', index=df.index)
#     new_columns['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
#     new_columns['cmf_signal'] = create_signal(new_columns['cmf'], method='range', index=df.index)
#     new_columns['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
#     new_columns['adl_signal'] = create_signal(new_columns['adl'].diff(), method='cross', index=df.index)
#     new_columns['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
#     new_columns['cci_signal'] = create_signal(new_columns['cci'], 100, -100, index=df.index)
#     # Pivot Points
#     new_columns['pivot'] = (df['high'] + df['low'] + df['close']) / 3
#     new_columns['pivot_signal'] = create_signal(df['close'] - new_columns['pivot'], method='cross', index=df.index)
#     new_columns['pp_r1'] = 2 * new_columns['pivot'] - df['low']
#     new_columns['pp_r1_signal'] = create_signal(df['close'] - new_columns['pp_r1'], method='cross', index=df.index)
#     new_columns['pp_s1'] = 2 * new_columns['pivot'] - df['high']
#     new_columns['pp_s1_signal'] = create_signal(df['close'] - new_columns['pp_s1'], method='cross', index=df.index)
#     new_columns['pp_r2'] = new_columns['pivot'] + (df['high'] - df['low'])
#     new_columns['pp_r2_signal'] = create_signal(df['close'] - new_columns['pp_r2'], method='cross', index=df.index)
#     new_columns['pp_s2'] = new_columns['pivot'] - (df['high'] - df['low'])
#     new_columns['pp_s2_signal'] = create_signal(df['close'] - new_columns['pp_s2'], method='cross', index=df.index)
#     # Fundamental Ratios (broadcast scalars to Series)
#     new_columns['p_e_ratio'] = df['close'] / info.get("trailingEps", np.nan)
#     new_columns['p_e_ratio_signal'] = create_signal(new_columns['p_e_ratio'], method='range', index=df.index)
#     new_columns['eps'] = pd.Series(info.get("trailingEps", np.nan), index=df.index)
#     new_columns['eps_signal'] = create_signal(new_columns['eps'], method='range', index=df.index)
#     new_columns['p_b_ratio'] = df['close'] / info.get("bookValue", np.nan)
#     new_columns['p_b_ratio_signal'] = create_signal(new_columns['p_b_ratio'], method='range', index=df.index)
#     new_columns['dividend_yield'] = pd.Series(info.get("dividendYield", 0) * 100, index=df.index)
#     new_columns['dividend_yield_signal'] = create_signal(new_columns['dividend_yield'], method='range', index=df.index)
#     new_columns['roe'] = pd.Series(info.get("returnOnEquity", np.nan), index=df.index)
#     new_columns['roe_signal'] = create_signal(new_columns['roe'], method='range', index=df.index)
#     new_columns['roce'] = pd.Series(info.get("returnOnCapitalEmployed", np.nan), index=df.index)
#     new_columns['roce_signal'] = create_signal(new_columns['roce'], method='range', index=df.index)
#     new_columns['revenue_growth'] = pd.Series(info.get("revenueGrowth", np.nan) * 100, index=df.index)
#     new_columns['revenue_growth_signal'] = create_signal(new_columns['revenue_growth'], method='range', index=df.index)
#     new_columns['net_profit_margin'] = pd.Series(info.get("netMargins", np.nan) * 100, index=df.index)
#     new_columns['net_profit_margin_signal'] = create_signal(new_columns['net_profit_margin'], method='range', index=df.index)
#     new_columns['de_ratio'] = pd.Series(info.get("debtToEquity", np.nan), index=df.index)
#     new_columns['de_ratio_signal'] = create_signal(new_columns['de_ratio'], method='range', index=df.index)
#     new_columns['current_ratio'] = pd.Series(info.get("currentRatio", np.nan), index=df.index)
#     new_columns['current_ratio_signal'] = create_signal(new_columns['current_ratio'], method='range', index=df.index)
#     new_columns['interest_coverage_ratio'] = pd.Series(info.get("ebitdaMargins", np.nan), index=df.index)
#     new_columns['interest_coverage_ratio_signal'] = create_signal(new_columns['interest_coverage_ratio'], method='range', index=df.index)
#     new_columns['ev_ebitda'] = pd.Series(calculate_ev_ebitda(info), index=df.index)
#     new_columns['ev_ebitda_signal'] = create_signal(new_columns['ev_ebitda'], method='range', index=df.index)
#     # Macroeconomic + AI Signals
#     new_columns['nifty_trend'] = pd.Series(calculate_nifty_trend(), index=df.index)
#     new_columns['nifty_trend_signal'] = new_columns['nifty_trend']
#     new_columns['fii_dii_trend'] = pd.Series(calculate_fii_dii_trend(), index=df.index)
#     new_columns['fii_dii_trend_signal'] = new_columns['fii_dii_trend']
#     # Extra data columns
#     for col in ['sectoral_index_trend', 'gdp_growth', 'cpi_inflation', 'rbi_repo_rate',
#                 'corp_earnings', 'put_call_ratio', 'india_vix', 'open_interest',
#                 'advance_decline_ratio', 'social_sentiment', 'retail_vs_institutional',
#                 'arima_signal', 'lstm_signal', 'rf_gb_prediction', 'cluster_signal',
#                 'rl_position_sizing']:
#         new_columns[col] = pd.Series(info.get(col, np.nan), index=df.index)
#         new_columns[f"{col}_signal"] = create_signal(new_columns[col], method='range', index=df.index)
#     # Concatenate all new columns to the DataFrame at once
#     new_df = pd.concat([pd.Series(v, index=df.index, name=k) for k, v in new_columns.items()], axis=1)
#     df = pd.concat([df, new_df], axis=1)
#     return df
# # symbols = [
# #     "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
# #     "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
# #     "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
# # ]
# # --- Main ---

# def stock_data_with_signals(symbol="TCS.NS", intervals=["1d", "15m"]):
#     all_data = []
#     for interval in intervals:
#         period = "6mo" if interval == "1d" else "60d"
#         print(f"Fetching {symbol} data for interval {interval}...")
#         df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
#         if df.empty:
#             print(f"⚠️ No data found for interval: {interval}")
#             continue

#         # Format columns
#         if isinstance(df.columns[0], tuple):
#             df.columns = ['_'.join(map(str, col)).strip().lower().replace(" ", "_") for col in df.columns]
#         else:
#             df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

#         if any("_" in col for col in df.columns):
#             df.columns = [col.split("_")[0] for col in df.columns]

#         if isinstance(df.index, pd.DatetimeIndex):
#             df['timestamp'] = df.index.tz_localize('UTC').tz_convert('Asia/Kolkata') if df.index.tz is None else df.index.tz_convert('Asia/Kolkata')
#             if interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
#                 df = df[(df['timestamp'].dt.time >= pd.to_datetime("09:15").time()) &
#                         (df['timestamp'].dt.time <= pd.to_datetime("15:30").time())]
#                 if df.empty:
#                     print(f"⚠️ No intraday data in market hours for {symbol} - {interval}.")
#                     continue
#         else:
#             print(f"❌ Expected datetime index not found for {symbol} at {interval}.")
#             continue

#         info = yf.Ticker(symbol).info
#         df = calculate_indicators(df, info)
#         df['symbol'] = symbol
#         df['interval'] = interval
#         df = df.convert_dtypes()
#         df = df.apply(lambda col: col.astype('float64') if col.dtype.name == 'Int64' else col)

#         all_data.append(df)

#     if not all_data:
#         print("❌ No data collected.")
#         return {"status": "error", "message": "No data collected for any interval."}

#     final_df = pd.concat(all_data)
#     final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]
#     final_df.to_csv(f"{symbol.replace('.NS','')}_combined_indicators.csv", index=True)
#     print("✅ CSV saved.")

#     upload_to_supabase(final_df, SUPABASE_TABLE)
#     return {"status": "success", "message": "Signals uploaded to Supabase"}

# # if __name__ == "__main__":
# #     symbol = "TCS.NS"
# #     intervals = ["1d", "15m"]
# #     all_data = []
# #     for interval in intervals:
# #         period = "6mo" if interval == "1d" else "60d"
# #         print(f"Fetching {symbol} data for interval {interval}...")
# #         df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
# #         if df.empty:
# #             print(f"⚠️ No data found for interval: {interval}")
# #             continue
# #         # Format columns
# #         if isinstance(df.columns[0], tuple):
# #             df.columns = ['_'.join(map(str, col)).strip().lower().replace(" ", "_") for col in df.columns]
# #         else:
# #             df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
# #         # Simplify column names if they include underscores like 'close_symbol'
# #         if any("_" in col for col in df.columns):
# #             df.columns = [col.split("_")[0] for col in df.columns]
# #         # Localize time
# #         if isinstance(df.index, pd.DatetimeIndex):
# #             df['timestamp'] = df.index.tz_localize('UTC').tz_convert('Asia/Kolkata') if df.index.tz is None else df.index.tz_convert('Asia/Kolkata')
# #             # Apply time filter only for intraday intervals
# #             if interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
# #                 df = df[(df['timestamp'].dt.time >= pd.to_datetime("09:15").time()) &
# #                         (df['timestamp'].dt.time <= pd.to_datetime("15:30").time())]
# #                 if df.empty:
# #                     print(f"⚠️ No intraday data available in market hours (09:15–15:30) for {symbol}. Skipping interval.")
# #                     continue
# #         else:
# #             print(f"❌ Expected datetime index not found for {symbol} at interval {interval}. Skipping.")
# #             continue
# #         info = yf.Ticker(symbol).info
# #         df = calculate_indicators(df, info)
# #         df['symbol'] = symbol
# #         df['interval'] = interval
# #         df = df.convert_dtypes()
# #         df = df.apply(lambda col: col.astype('float64') if col.dtype.name == 'Int64' else col)
# #         all_data.append(df)
# #     if not all_data:
# #         print("❌ No data collected for any interval. Aborting.")
# #     else:
# #         final_df = pd.concat(all_data)
# #         final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]  # Drop double-suffix columns
# #         # Save to CSV
# #         final_df.to_csv(f"{symbol.replace('.NS','')}_combined_indicators3.csv", index=True)
# #         print("✅ Combined CSV saved.")
        
# #         # Upload to Supabase
# #         upload_to_supabase(final_df, SUPABASE_TABLE)
# #         upload_to_supabase(final_df, SUPABASE_TABLE)
# # symbols = [
# #     "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
# #     "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
# #     "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
# # ]

# from pathlib import Path
# # Define the full script content as a string (truncated here for brevity)
# script_content = '''<import yfinance as yf
# import pandas as pd
# import numpy as np
# import ta
# from datetime import datetime
# import requests
# import warnings
# # Suppress FutureWarnings from yfinance and ta libraries
# warnings.filterwarnings("ignore", category=FutureWarning, module="yfinance")
# warnings.filterwarnings("ignore", category=FutureWarning, module="ta.trend")
# # === Supabase Configuration ===
# SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
# SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2lkb256YXBod3RtY2Z2b29oIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEc"
# SUPABASE_TABLE = "stock_data_with_signals"
# SUPABASE_HEADERS = {
#     "apikey": SUPABASE_API_KEY,
#     "Authorization": f"Bearer {SUPABASE_API_KEY}",
#     "Content-Type": "application/json",
#     "Prefer": "resolution=merge-duplicates"
# }
# # --- Utility Functions ---
# def create_signal(series, upper=None, lower=None, method='range', index=None):
#     # Convert scalar to Series if necessary
#     if np.isscalar(series) or isinstance(series, (int, float, np.number)):
#         if index is None:
#             raise ValueError("Index must be provided for scalar inputs to create_signal")
#         series = pd.Series(series, index=index)
#     if series.isna().all() or series.nunique(dropna=True) <= 1:
#         return pd.Series(["Unknown"] * len(series), index=series.index)
#     if method == 'range':
#         try:
#             return pd.qcut(series.rank(method='first'), q=3, labels=["Low", "Medium", "High"])
#         except ValueError:
#             return pd.Series(["Unknown"] * len(series), index=series.index)
#     elif method == 'cross':
#         return np.where(series > 0, "Bullish", np.where(series < 0, "Bearish", "Neutral"))
#     return pd.Series(["Unknown"] * len(series), index=series.index)
# def calculate_ev_ebitda(info):
#     try:
#         ev = info.get("enterpriseValue", np.nan)
#         ebitda = info.get("ebitda", np.nan)
#         return ev / ebitda if ev and ebitda else np.nan
#     except:
#         return np.nan
# def calculate_nifty_trend():
#     nifty = yf.Ticker("^NSEI")
#     hist = nifty.history(period="6mo")
#     if hist.empty:
#         return "Neutral"
#     ma20 = hist['Close'].rolling(20).mean().iloc[-1]
#     ma50 = hist['Close'].rolling(50).mean().iloc[-1]
#     return "Bullish" if ma20 > ma50 else "Bearish" if ma20 < ma50 else "Neutral"
# def calculate_fii_dii_trend():
#     fii_net, dii_net = 1450, -850  # Placeholder
#     if fii_net > 0 and dii_net > 0: return "Strong Bullish"
#     if fii_net < 0 and dii_net < 0: return "Strong Bearish"
#     if fii_net > 0 and dii_net < 0: return "Bullish"
#     if fii_net < 0 and dii_net > 0: return "Bearish"
#     return "Neutral"
# def get_supabase_table_schema(table_name, supabase_url, supabase_api_key):
#     headers = {
#         "apikey": supabase_api_key,
#         "Authorization": f"Bearer {supabase_api_key}",
#     }
#     response = requests.get(f"{supabase_url}/rest/v1/{table_name}?select=*&limit=1", headers=headers)
#     if response.status_code == 200:
#         sample_data = response.json()
#         if sample_data:
#             return list(sample_data[0].keys())
#     print("⚠️ Failed to fetch Supabase table schema. Falling back to minimal columns.")
#     return ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'symbol', 'interval']
#     df = df.loc[:, ~df.columns.duplicated()]
#     if 'adj' in df.columns:
#         df = df.drop(columns=['adj'])
# def upload_to_supabase(df, table_name):
#     url = f"{SUPABASE_URL}/rest/v1/{table_name}"
#     headers = {
#         "apikey": SUPABASE_API_KEY,
#         "Authorization": f"Bearer {SUPABASE_API_KEY}",
#         "Content-Type": "application/json",
#         "Prefer": "return=minimal"
#     }
#     # Remove duplicate columns
#     df = df.loc[:, ~df.columns.duplicated()]
#     # Drop unwanted column
#     if 'adj' in df.columns:
#         df = df.drop(columns=['adj'])
#     # Convert 'volume' to int where possible
#     if 'volume' in df.columns:
#         try:
#             df['volume'] = df['volume'].dropna().astype(int)
#         except Exception:
#             print("⚠️ Could not convert volume to int. Keeping as float.")
#     # Replace NaNs with None
#     df = df.replace({np.nan: None})
#     # Helper: Safely handle various types for JSON
#     def safe_json(obj):
#         if isinstance(obj, (pd.Timestamp, np.datetime64)):
#             return str(obj)
#         elif isinstance(obj, (np.float64, np.float32, np.float16)):
#             return float(obj)
#         elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
#             return int(obj)
#         elif isinstance(obj, (np.bool_, bool)):
#             return bool(obj)
#         elif pd.isna(obj) or obj is None:
#             return None
#         return str(obj)
#     chunk_size = 1000
#     total_rows = len(df)
#     for start in range(0, total_rows, chunk_size):
#         end = start + chunk_size
#         chunk = df.iloc[start:end]
#         # Drop fully empty rows
#         chunk = chunk.dropna(how='all')
#         if chunk.empty:
#             print(f"⚠️ Skipping rows {start}–{end}: all rows empty.")
#             continue
#         data = chunk.to_dict(orient="records")
#         if not data:
#             print(f"⚠️ Skipping rows {start}–{end}: empty JSON records.")
#             continue
#         # Debug logs to trace issue
#         print(f"🔄 Uploading rows {start}–{end}")
#         print("🧪 Sample row:", data[0])
#         print("🧾 Columns:", list(chunk.columns))
#         try:
#             json_data = json.dumps(data, default=safe_json)
#             response = requests.post(url, headers=headers, data=json_data)
#             if response.status_code != 201:
#                 print(f"❌ Upload failed for rows {start}–{end}: {response.status_code} – {response.text}")
#             else:
#                 print(f"✅ Uploaded rows {start}–{min(end, total_rows)}")
#         except Exception as e:
#             print(f"❌ Exception during upload of rows {start}–{end}: {str(e)}")
            
#             # --- Indicators ---
# def calculate_indicators(df, info):
#     # Initialize a dictionary to collect new columns
#     new_columns = {}
#     # Assign base columns
#     for base_col in ['open', 'high', 'low', 'close', 'adj_close', 'volume']:
#         matches = [col for col in df.columns if base_col in col]
#         if matches:
#             new_columns[base_col] = df[matches[0]]
#     if 'close' not in df.columns and 'close' not in new_columns:
#         raise ValueError(f"The 'close' column is missing from the DataFrame. Columns found: {df.columns}")
#     # Technical Indicators
#     new_columns['sma_20'] = ta.trend.sma_indicator(df['close'], 20)
#     new_columns['sma_20_signal'] = create_signal(df['close'] - new_columns['sma_20'], method='cross', index=df.index)
#     new_columns['ema_20'] = ta.trend.ema_indicator(df['close'], 20)
#     new_columns['ema_20_signal'] = create_signal(new_columns['ema_20'] - new_columns['sma_20'], method='cross', index=df.index)
#     new_columns['wma_20'] = df['close'].rolling(20).apply(lambda x: np.average(x, weights=range(1, 21)))
#     new_columns['wma_20_signal'] = create_signal(df['close'] - new_columns['wma_20'], method='cross', index=df.index)
#     tema = 3 * ta.trend.ema_indicator(df['close'], 20) - 3 * df['close'].ewm(span=20).mean() + df['close'].ewm(span=20).mean()
#     new_columns['tema_20'] = tema
#     new_columns['tema_20_signal'] = create_signal(df['close'] - new_columns['tema_20'], method='cross', index=df.index)
#     new_columns['macd'] = ta.trend.macd_diff(df['close'])
#     new_columns['macd_signal'] = create_signal(new_columns['macd'], 0.0, 0.0, method='cross', index=df.index)
#     new_columns['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
#     new_columns['adx_signal'] = create_signal(new_columns['adx'], 25, 20, index=df.index)
#     new_columns['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
#     new_columns['sar_signal'] = create_signal(df['close'] - new_columns['sar'], method='cross', index=df.index)
#     ich = ta.trend.IchimokuIndicator(df['high'], df['low'])
#     new_columns['ichimoku_base_line'] = ich.ichimoku_base_line()
#     new_columns['ichimoku_base_line_signal'] = create_signal(df['close'] - new_columns['ichimoku_base_line'], method='cross', index=df.index)
#     new_columns['ichimoku_conversion'] = ich.ichimoku_conversion_line()
#     new_columns['ichimoku_conversion_signal'] = create_signal(df['close'] - new_columns['ichimoku_conversion'], method='cross', index=df.index)
#     new_columns['ichimoku_a'] = ich.ichimoku_a()
#     new_columns['ichimoku_a_signal'] = create_signal(df['close'] - new_columns['ichimoku_a'], method='cross', index=df.index)
#     new_columns['ichimoku_b'] = ich.ichimoku_b()
#     new_columns['ichimoku_b_signal'] = create_signal(df['close'] - new_columns['ichimoku_b'], method='cross', index=df.index)
#     new_columns['rsi'] = ta.momentum.rsi(df['close'], 14)
#     new_columns['rsi_signal'] = create_signal(new_columns['rsi'], 70, 30, index=df.index)
#     stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
#     new_columns['stoch_k'] = stoch.stoch()
#     new_columns['stoch_k_signal'] = create_signal(new_columns['stoch_k'], 80, 20, index=df.index)
#     new_columns['stoch_d'] = stoch.stoch_signal()
#     new_columns['stoch_d_signal'] = create_signal(new_columns['stoch_d'], 80, 20, index=df.index)
#     new_columns['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
#     new_columns['willr_signal'] = create_signal(new_columns['willr'], -20, -80, index=df.index)
#     new_columns['roc'] = ta.momentum.roc(df['close'], 12)
#     new_columns['roc_signal'] = create_signal(new_columns['roc'], 0, 0, method='cross', index=df.index)
#     new_columns['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
#     new_columns['mfi_signal'] = create_signal(new_columns['mfi'], 80, 20, index=df.index)
#     bb = ta.volatility.BollingerBands(df['close'])
#     new_columns['bb_bbm'] = bb.bollinger_mavg()
#     new_columns['bb_bbm_signal'] = create_signal(df['close'] - new_columns['bb_bbm'], method='cross', index=df.index)
#     new_columns['bb_bbh'] = bb.bollinger_hband()
#     new_columns['bb_bbh_signal'] = create_signal(df['close'] - new_columns['bb_bbh'], method='cross', index=df.index)
#     new_columns['bb_bbl'] = bb.bollinger_lband()
#     new_columns['bb_bbl_signal'] = create_signal(df['close'] - new_columns['bb_bbl'], method='cross', index=df.index)
#     new_columns['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
#     new_columns['atr_signal'] = create_signal(new_columns['atr'], method='range', index=df.index)
#     new_columns['stddev'] = df['close'].rolling(20).std()
#     new_columns['stddev_signal'] = create_signal(new_columns['stddev'], method='range', index=df.index)
#     new_columns['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
#     new_columns['obv_signal'] = create_signal(new_columns['obv'].diff(), method='cross', index=df.index)
#     tp = (df['high'] + df['low'] + df['close']) / 3
#     new_columns['vwap'] = (tp * df['volume']).cumsum() / df['volume'].cumsum()
#     new_columns['vwap_signal'] = create_signal(df['close'] - new_columns['vwap'], method='cross', index=df.index)
#     new_columns['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
#     new_columns['cmf_signal'] = create_signal(new_columns['cmf'], method='range', index=df.index)
#     new_columns['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
#     new_columns['adl_signal'] = create_signal(new_columns['adl'].diff(), method='cross', index=df.index)
#     new_columns['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
#     new_columns['cci_signal'] = create_signal(new_columns['cci'], 100, -100, index=df.index)
#     # Pivot Points
#     new_columns['pivot'] = (df['high'] + df['low'] + df['close']) / 3
#     new_columns['pivot_signal'] = create_signal(df['close'] - new_columns['pivot'], method='cross', index=df.index)
#     new_columns['pp_r1'] = 2 * new_columns['pivot'] - df['low']
#     new_columns['pp_r1_signal'] = create_signal(df['close'] - new_columns['pp_r1'], method='cross', index=df.index)
#     new_columns['pp_s1'] = 2 * new_columns['pivot'] - df['high']
#     new_columns['pp_s1_signal'] = create_signal(df['close'] - new_columns['pp_s1'], method='cross', index=df.index)
#     new_columns['pp_r2'] = new_columns['pivot'] + (df['high'] - df['low'])
#     new_columns['pp_r2_signal'] = create_signal(df['close'] - new_columns['pp_r2'], method='cross', index=df.index)
#     new_columns['pp_s2'] = new_columns['pivot'] - (df['high'] - df['low'])
#     new_columns['pp_s2_signal'] = create_signal(df['close'] - new_columns['pp_s2'], method='cross', index=df.index)
#     # Fundamental Ratios (broadcast scalars to Series)
#     new_columns['p_e_ratio'] = df['close'] / info.get("trailingEps", np.nan)
#     new_columns['p_e_ratio_signal'] = create_signal(new_columns['p_e_ratio'], method='range', index=df.index)
#     new_columns['eps'] = pd.Series(info.get("trailingEps", np.nan), index=df.index)
#     new_columns['eps_signal'] = create_signal(new_columns['eps'], method='range', index=df.index)
#     new_columns['p_b_ratio'] = df['close'] / info.get("bookValue", np.nan)
#     new_columns['p_b_ratio_signal'] = create_signal(new_columns['p_b_ratio'], method='range', index=df.index)
#     new_columns['dividend_yield'] = pd.Series(info.get("dividendYield", 0) * 100, index=df.index)
#     new_columns['dividend_yield_signal'] = create_signal(new_columns['dividend_yield'], method='range', index=df.index)
#     new_columns['roe'] = pd.Series(info.get("returnOnEquity", np.nan), index=df.index)
#     new_columns['roe_signal'] = create_signal(new_columns['roe'], method='range', index=df.index)
#     new_columns['roce'] = pd.Series(info.get("returnOnCapitalEmployed", np.nan), index=df.index)
#     new_columns['roce_signal'] = create_signal(new_columns['roce'], method='range', index=df.index)
#     new_columns['revenue_growth'] = pd.Series(info.get("revenueGrowth", np.nan) * 100, index=df.index)
#     new_columns['revenue_growth_signal'] = create_signal(new_columns['revenue_growth'], method='range', index=df.index)
#     new_columns['net_profit_margin'] = pd.Series(info.get("netMargins", np.nan) * 100, index=df.index)
#     new_columns['net_profit_margin_signal'] = create_signal(new_columns['net_profit_margin'], method='range', index=df.index)
#     new_columns['de_ratio'] = pd.Series(info.get("debtToEquity", np.nan), index=df.index)
#     new_columns['de_ratio_signal'] = create_signal(new_columns['de_ratio'], method='range', index=df.index)
#     new_columns['current_ratio'] = pd.Series(info.get("currentRatio", np.nan), index=df.index)
#     new_columns['current_ratio_signal'] = create_signal(new_columns['current_ratio'], method='range', index=df.index)
#     new_columns['interest_coverage_ratio'] = pd.Series(info.get("ebitdaMargins", np.nan), index=df.index)
#     new_columns['interest_coverage_ratio_signal'] = create_signal(new_columns['interest_coverage_ratio'], method='range', index=df.index)
#     new_columns['ev_ebitda'] = pd.Series(calculate_ev_ebitda(info), index=df.index)
#     new_columns['ev_ebitda_signal'] = create_signal(new_columns['ev_ebitda'], method='range', index=df.index)
#     # Macroeconomic + AI Signals
#     new_columns['nifty_trend'] = pd.Series(calculate_nifty_trend(), index=df.index)
#     new_columns['nifty_trend_signal'] = new_columns['nifty_trend']
#     new_columns['fii_dii_trend'] = pd.Series(calculate_fii_dii_trend(), index=df.index)
#     new_columns['fii_dii_trend_signal'] = new_columns['fii_dii_trend']
#     # Extra data columns
#     for col in ['sectoral_index_trend', 'gdp_growth', 'cpi_inflation', 'rbi_repo_rate',
#                 'corp_earnings', 'put_call_ratio', 'india_vix', 'open_interest',
#                 'advance_decline_ratio', 'social_sentiment', 'retail_vs_institutional',
#                 'arima_signal', 'lstm_signal', 'rf_gb_prediction', 'cluster_signal',
#                 'rl_position_sizing']:
#         new_columns[col] = pd.Series(info.get(col, np.nan), index=df.index)
#         new_columns[f"{col}_signal"] = create_signal(new_columns[col], method='range', index=df.index)
#     # Concatenate all new columns to the DataFrame at once
#     new_df = pd.concat([pd.Series(v, index=df.index, name=k) for k, v in new_columns.items()], axis=1)
#     df = pd.concat([df, new_df], axis=1)
#     return df
# # symbols = [
# #     "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
# #     "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
# #     "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
# # ]
# # --- Main ---
# # if __name__ == "__main__":
# #     symbol = "TCS.NS"
# #     intervals = ["1d", "15m"]
# #     all_data = []
# #     for interval in intervals:
# #         period = "6mo" if interval == "1d" else "60d"
# #         print(f"Fetching {symbol} data for interval {interval}...")
# #         df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
# #         if df.empty:
# #             print(f"⚠️ No data found for interval: {interval}")
# #             continue
# #         # Format columns
# #         if isinstance(df.columns[0], tuple):
# #             df.columns = ['_'.join(map(str, col)).strip().lower().replace(" ", "_") for col in df.columns]
# #         else:
# #             df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
# #         # Simplify column names if they include underscores like 'close_symbol'
# #         if any("_" in col for col in df.columns):
# #             df.columns = [col.split("_")[0] for col in df.columns]
# #         # Localize time
# #         if isinstance(df.index, pd.DatetimeIndex):
# #             df['timestamp'] = df.index.tz_localize('UTC').tz_convert('Asia/Kolkata') if df.index.tz is None else df.index.tz_convert('Asia/Kolkata')
# #             # Apply time filter only for intraday intervals
# #             if interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
# #                 df = df[(df['timestamp'].dt.time >= pd.to_datetime("09:15").time()) &
# #                         (df['timestamp'].dt.time <= pd.to_datetime("15:30").time())]
# #                 if df.empty:
# #                     print(f"⚠️ No intraday data available in market hours (09:15–15:30) for {symbol}. Skipping interval.")
# #                     continue
# #         else:
# #             print(f"❌ Expected datetime index not found for {symbol} at interval {interval}. Skipping.")
# #             continue
# #         info = yf.Ticker(symbol).info
# #         df = calculate_indicators(df, info)
# #         df['symbol'] = symbol
# #         df['interval'] = interval
# #         df = df.convert_dtypes()
# #         df = df.apply(lambda col: col.astype('float64') if col.dtype.name == 'Int64' else col)
# #         all_data.append(df)
# #     if not all_data:
# #         print("❌ No data collected for any interval. Aborting.")
# #     else:
# #         final_df = pd.concat(all_data)
# #         final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]  # Drop double-suffix columns
# #         # Save to CSV
# #         final_df.to_csv(f"{symbol.replace('.NS','')}_combined_indicators3.csv", index=True)
# #         print("✅ Combined CSV saved.")
        
# #         # Upload to Supabase
# #         upload_to_supabase(final_df, SUPABASE_TABLE)
# # #         upload_to_supabase(final_df, SUPABASE_TABLE)
# # # symbols = [
# # #     "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
# # #     "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
# # #     "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
# # # ]>'''  # Placeholder
# # # Replace the placeholder with the actual script content provided by the user
# # script_content = script_content.replace("<INSERT FULL SCRIPT HERE>", '''import yfinance as yf
# # import pandas as pd
# # import numpy as np
# # import ta
# # from datetime import datetime
# # import requests
# # import warnings
# # ... [rest of your code here]
# # ''')
# # # Define the file path
# # file_path = Path(r"D:\/stock_indicators_upload.py")
# # # Save the script to a .py file
# # with open(file_path, "w", encoding="utf-8") as f:
# #     f.write(script_content)
# # file_path

# def stock_data_with_signals(symbol="TCS.NS", intervals=["1d", "15m"]):
#     all_data = []
#     for interval in intervals:
#         period = "6mo" if interval == "1d" else "60d"
#         print(f"Fetching {symbol} data for interval {interval}...")
#         df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
#         if df.empty:
#             print(f"⚠️ No data found for interval: {interval}")
#             continue

#         # Format columns
#         if isinstance(df.columns[0], tuple):
#             df.columns = ['_'.join(map(str, col)).strip().lower().replace(" ", "_") for col in df.columns]
#         else:
#             df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

#         if any("_" in col for col in df.columns):
#             df.columns = [col.split("_")[0] for col in df.columns]

#         if isinstance(df.index, pd.DatetimeIndex):
#             df['timestamp'] = df.index.tz_localize('UTC').tz_convert('Asia/Kolkata') if df.index.tz is None else df.index.tz_convert('Asia/Kolkata')
#             if interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
#                 df = df[(df['timestamp'].dt.time >= pd.to_datetime("09:15").time()) &
#                         (df['timestamp'].dt.time <= pd.to_datetime("15:30").time())]
#                 if df.empty:
#                     print(f"⚠️ No intraday data in market hours for {symbol} - {interval}.")
#                     continue
#         else:
#             print(f"❌ Expected datetime index not found for {symbol} at {interval}.")
#             continue

#         info = yf.Ticker(symbol).info
#         df = calculate_indicators(df, info)
#         df['symbol'] = symbol
#         df['interval'] = interval
#         df = df.convert_dtypes()
#         df = df.apply(lambda col: col.astype('float64') if col.dtype.name == 'Int64' else col)

#         all_data.append(df)

#     if not all_data:
#         print("❌ No data collected.")
#         return {"status": "error", "message": "No data collected for any interval."}

#     final_df = pd.concat(all_data)
#     final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]
#     final_df.to_csv(f"{symbol.replace('.NS','')}_combined_indicators.csv", index=True)
#     print("✅ CSV saved.")

#     upload_to_supabase(final_df, SUPABASE_TABLE)
#     return {"status": "success", "message": "Signals uploaded to Supabase"}





import yfinance as yf
import pandas as pd
import numpy as np
import ta
from datetime import datetime
import requests
import warnings
import json

# Suppress FutureWarnings from yfinance and ta libraries
warnings.filterwarnings("ignore", category=FutureWarning, module="yfinance")
warnings.filterwarnings("ignore", category=FutureWarning, module="ta.trend")

# === Supabase Configuration ===
SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2lkb256YXBod3RtY2Z2b29oIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEc"
SUPABASE_TABLE = "stock_data_with_signals"
SUPABASE_HEADERS = {
    "apikey": SUPABASE_API_KEY,
    "Authorization": f"Bearer {SUPABASE_API_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}

# --- Utility Functions ---
def create_signal(series, upper=None, lower=None, method='range', index=None):
    # Convert scalar to Series if necessary
    if np.isscalar(series) or isinstance(series, (int, float, np.number)):
        if index is None:
            raise ValueError("Index must be provided for scalar inputs to create_signal")
        series = pd.Series(series, index=index)
    if series.isna().all() or series.nunique(dropna=True) <= 1:
        return pd.Series(["Unknown"] * len(series), index=series.index)
    if method == 'range':
        try:
            return pd.qcut(series.rank(method='first'), q=3, labels=["Low", "Medium", "High"])
        except ValueError:
            return pd.Series(["Unknown"] * len(series), index=series.index)
    elif method == 'cross':
        return np.where(series > 0, "Bullish", np.where(series < 0, "Bearish", "Neutral"))
    return pd.Series(["Unknown"] * len(series), index=series.index)

def calculate_ev_ebitda(info):
    try:
        ev = info.get("enterpriseValue", np.nan)
        ebitda = info.get("ebitda", np.nan)
        return ev / ebitda if ev and ebitda else np.nan
    except:
        return np.nan

def calculate_nifty_trend():
    nifty = yf.Ticker("^NSEI")
    hist = nifty.history(period="6mo")
    if hist.empty:
        return "Neutral"
    ma20 = hist['Close'].rolling(20).mean().iloc[-1]
    ma50 = hist['Close'].rolling(50).mean().iloc[-1]
    return "Bullish" if ma20 > ma50 else "Bearish" if ma20 < ma50 else "Neutral"

def calculate_fii_dii_trend():
    fii_net, dii_net = 1450, -850  # Placeholder
    if fii_net > 0 and dii_net > 0: return "Strong Bullish"
    if fii_net < 0 and dii_net < 0: return "Strong Bearish"
    if fii_net > 0 and dii_net < 0: return "Bullish"
    if fii_net < 0 and dii_net > 0: return "Bearish"
    return "Neutral"

def get_supabase_table_schema(table_name, supabase_url, supabase_api_key):
    headers = {
        "apikey": supabase_api_key,
        "Authorization": f"Bearer {supabase_api_key}",
    }
    response = requests.get(f"{supabase_url}/rest/v1/{table_name}?select=*&limit=1", headers=headers)
    if response.status_code == 200:
        sample_data = response.json()
        if sample_data:
            return list(sample_data[0].keys())
    print("⚠️ Failed to fetch Supabase table schema. Falling back to minimal columns.")
    return ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'symbol', 'interval']

def upload_to_supabase(df, table_name):
    url = f"{SUPABASE_URL}/rest/v1/{table_name}"
    headers = {
        "apikey": SUPABASE_API_KEY,
        "Authorization": f"Bearer {SUPABASE_API_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal"
    }
    # Remove duplicate columns
    df = df.loc[:, ~df.columns.duplicated()]
    # Drop unwanted column
    if 'adj' in df.columns:
        df = df.drop(columns=['adj'])
    # Convert 'volume' to int where possible
    if 'volume' in df.columns:
        try:
            df['volume'] = df['volume'].dropna().astype(int)
        except Exception:
            print("⚠️ Could not convert volume to int. Keeping as float.")
    # Replace NaNs with None
    df = df.replace({np.nan: None})
    # Helper: Safely handle various types for JSON
    def safe_json(obj):
        if isinstance(obj, (pd.Timestamp, np.datetime64)):
            return str(obj)
        elif isinstance(obj, (np.float64, np.float32, np.float16)):
            return float(obj)
        elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        elif isinstance(obj, (np.bool_, bool)):
            return bool(obj)
        elif pd.isna(obj) or obj is None:
            return None
        return str(obj)
    
    chunk_size = 1000
    total_rows = len(df)
    for start in range(0, total_rows, chunk_size):
        end = start + chunk_size
        chunk = df.iloc[start:end]
        # Drop fully empty rows
        chunk = chunk.dropna(how='all')
        if chunk.empty:
            print(f"⚠️ Skipping rows {start}–{end}: all rows empty.")
            continue
        data = chunk.to_dict(orient="records")
        if not data:
            print(f"⚠️ Skipping rows {start}–{end}: empty JSON records.")
            continue
        # Debug logs to trace issue
        print(f"🔄 Uploading rows {start}–{end}")
        print("🧪 Sample row:", data[0])
        print("🧾 Columns:", list(chunk.columns))
        try:
            json_data = json.dumps(data, default=safe_json)
            response = requests.post(url, headers=headers, data=json_data)
            if response.status_code != 201:
                print(f"❌ Upload failed for rows {start}–{end}: {response.status_code} – {response.text}")
            else:
                print(f"✅ Uploaded rows {start}–{min(end, total_rows)}")
        except Exception as e:
            print(f"❌ Exception during upload of rows {start}–{end}: {str(e)}")

# --- Indicators ---
def calculate_indicators(df, info):
    new_columns = {}
    for base_col in ['open', 'high', 'low', 'close', 'adj_close', 'volume']:
        matches = [col for col in df.columns if base_col in col]
        if matches:
            new_columns[base_col] = df[matches[0]]
    if 'close' not in df.columns and 'close' not in new_columns:
        raise ValueError(f"The 'close' column is missing from the DataFrame. Columns found: {df.columns}")
    
    # Technical Indicators
    new_columns['sma_20'] = ta.trend.sma_indicator(df['close'], 20)
    new_columns['sma_20_signal'] = create_signal(df['close'] - new_columns['sma_20'], method='cross', index=df.index)
    new_columns['ema_20'] = ta.trend.ema_indicator(df['close'], 20)
    new_columns['ema_20_signal'] = create_signal(new_columns['ema_20'] - new_columns['sma_20'], method='cross', index=df.index)
    new_columns['wma_20'] = df['close'].rolling(20).apply(lambda x: np.average(x, weights=range(1, 21)))
    new_columns['wma_20_signal'] = create_signal(df['close'] - new_columns['wma_20'], method='cross', index=df.index)
    tema = 3 * ta.trend.ema_indicator(df['close'], 20) - 3 * df['close'].ewm(span=20).mean() + df['close'].ewm(span=20).mean()
    new_columns['tema_20'] = tema
    new_columns['tema_20_signal'] = create_signal(df['close'] - new_columns['tema_20'], method='cross', index=df.index)
    new_columns['macd'] = ta.trend.macd_diff(df['close'])
    new_columns['macd_signal'] = create_signal(new_columns['macd'], 0.0, 0.0, method='cross', index=df.index)
    new_columns['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
    new_columns['adx_signal'] = create_signal(new_columns['adx'], 25, 20, index=df.index)
    new_columns['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
    new_columns['sar_signal'] = create_signal(df['close'] - new_columns['sar'], method='cross', index=df.index)
    ich = ta.trend.IchimokuIndicator(df['high'], df['low'])
    new_columns['ichimoku_base_line'] = ich.ichimoku_base_line()
    new_columns['ichimoku_base_line_signal'] = create_signal(df['close'] - new_columns['ichimoku_base_line'], method='cross', index=df.index)
    new_columns['ichimoku_conversion'] = ich.ichimoku_conversion_line()
    new_columns['ichimoku_conversion_signal'] = create_signal(df['close'] - new_columns['ichimoku_conversion'], method='cross', index=df.index)
    new_columns['ichimoku_a'] = ich.ichimoku_a()
    new_columns['ichimoku_a_signal'] = create_signal(df['close'] - new_columns['ichimoku_a'], method='cross', index=df.index)
    new_columns['ichimoku_b'] = ich.ichimoku_b()
    new_columns['ichimoku_b_signal'] = create_signal(df['close'] - new_columns['ichimoku_b'], method='cross', index=df.index)
    new_columns['rsi'] = ta.momentum.rsi(df['close'], 14)
    new_columns['rsi_signal'] = create_signal(new_columns['rsi'], 70, 30, index=df.index)
    stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
    new_columns['stoch_k'] = stoch.stoch()
    new_columns['stoch_k_signal'] = create_signal(new_columns['stoch_k'], 80, 20, index=df.index)
    new_columns['stoch_d'] = stoch.stoch_signal()
    new_columns['stoch_d_signal'] = create_signal(new_columns['stoch_d'], 80, 20, index=df.index)
    new_columns['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
    new_columns['willr_signal'] = create_signal(new_columns['willr'], -20, -80, index=df.index)
    new_columns['roc'] = ta.momentum.roc(df['close'], 12)
    new_columns['roc_signal'] = create_signal(new_columns['roc'], 0, 0, method='cross', index=df.index)
    new_columns['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
    new_columns['mfi_signal'] = create_signal(new_columns['mfi'], 80, 20, index=df.index)
    bb = ta.volatility.BollingerBands(df['close'])
    new_columns['bb_bbm'] = bb.bollinger_mavg()
    new_columns['bb_bbm_signal'] = create_signal(df['close'] - new_columns['bb_bbm'], method='cross', index=df.index)
    new_columns['bb_bbh'] = bb.bollinger_hband()
    new_columns['bb_bbh_signal'] = create_signal(df['close'] - new_columns['bb_bbh'], method='cross', index=df.index)
    new_columns['bb_bbl'] = bb.bollinger_lband()
    new_columns['bb_bbl_signal'] = create_signal(df['close'] - new_columns['bb_bbl'], method='cross', index=df.index)
    new_columns['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
    new_columns['atr_signal'] = create_signal(new_columns['atr'], method='range', index=df.index)
    new_columns['stddev'] = df['close'].rolling(20).std()
    new_columns['stddev_signal'] = create_signal(new_columns['stddev'], method='range', index=df.index)
    new_columns['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
    new_columns['obv_signal'] = create_signal(new_columns['obv'].diff(), method='cross', index=df.index)
    tp = (df['high'] + df['low'] + df['close']) / 3
    new_columns['vwap'] = (tp * df['volume']).cumsum() / df['volume'].cumsum()
    new_columns['vwap_signal'] = create_signal(df['close'] - new_columns['vwap'], method='cross', index=df.index)
    new_columns['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
    new_columns['cmf_signal'] = create_signal(new_columns['cmf'], method='range', index=df.index)
    new_columns['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
    new_columns['adl_signal'] = create_signal(new_columns['adl'].diff(), method='cross', index=df.index)
    new_columns['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
    new_columns['cci_signal'] = create_signal(new_columns['cci'], 100, -100, index=df.index)

    # Pivot Points
    new_columns['pivot'] = (df['high'] + df['low'] + df['close']) / 3
    new_columns['pivot_signal'] = create_signal(df['close'] - new_columns['pivot'], method='cross', index=df.index)
    new_columns['pp_r1'] = 2 * new_columns['pivot'] - df['low']
    new_columns['pp_r1_signal'] = create_signal(df['close'] - new_columns['pp_r1'], method='cross', index=df.index)
    new_columns['pp_s1'] = 2 * new_columns['pivot'] - df['high']
    new_columns['pp_s1_signal'] = create_signal(df['close'] - new_columns['pp_s1'], method='cross', index=df.index)
    new_columns['pp_r2'] = new_columns['pivot'] + (df['high'] - df['low'])
    new_columns['pp_r2_signal'] = create_signal(df['close'] - new_columns['pp_r2'], method='cross', index=df.index)
    new_columns['pp_s2'] = new_columns['pivot'] - (df['high'] - df['low'])
    new_columns['pp_s2_signal'] = create_signal(df['close'] - new_columns['pp_s2'], method='cross', index=df.index)

    # Fundamental Ratios (broadcast scalars to Series)
    new_columns['p_e_ratio'] = df['close'] / info.get("trailingEps", np.nan)
    new_columns['p_e_ratio_signal'] = create_signal(new_columns['p_e_ratio'], method='range', index=df.index)
    new_columns['eps'] = pd.Series(info.get("trailingEps", np.nan), index=df.index)
    new_columns['eps_signal'] = create_signal(new_columns['eps'], method='range', index=df.index)
    new_columns['p_b_ratio'] = df['close'] / info.get("bookValue", np.nan)
    new_columns['p_b_ratio_signal'] = create_signal(new_columns['p_b_ratio'], method='range', index=df.index)
    new_columns['dividend_yield'] = pd.Series(info.get("dividendYield", 0) * 100, index=df.index)
    new_columns['dividend_yield_signal'] = create_signal(new_columns['dividend_yield'], method='range', index=df.index)
    new_columns['roe'] = pd.Series(info.get("returnOnEquity", np.nan), index=df.index)
    new_columns['roe_signal'] = create_signal(new_columns['roe'], method='range', index=df.index)
    new_columns['roce'] = pd.Series(info.get("returnOnCapitalEmployed", np.nan), index=df.index)
    new_columns['roce_signal'] = create_signal(new_columns['roce'], method='range', index=df.index)
    new_columns['revenue_growth'] = pd.Series(info.get("revenueGrowth", np.nan) * 100, index=df.index)
    new_columns['revenue_growth_signal'] = create_signal(new_columns['revenue_growth'], method='range', index=df.index)
    new_columns['net_profit_margin'] = pd.Series(info.get("netMargins", np.nan) * 100, index=df.index)
    new_columns['net_profit_margin_signal'] = create_signal(new_columns['net_profit_margin'], method='range', index=df.index)
    new_columns['de_ratio'] = pd.Series(info.get("debtToEquity", np.nan), index=df.index)
    new_columns['de_ratio_signal'] = create_signal(new_columns['de_ratio'], method='range', index=df.index)
    new_columns['current_ratio'] = pd.Series(info.get("currentRatio", np.nan), index=df.index)
    new_columns['current_ratio_signal'] = create_signal(new_columns['current_ratio'], method='range', index=df.index)
    new_columns['interest_coverage_ratio'] = pd.Series(info.get("ebitdaMargins", np.nan), index=df.index)
    new_columns['interest_coverage_ratio_signal'] = create_signal(new_columns['interest_coverage_ratio'], method='range', index=df.index)
    new_columns['ev_ebitda'] = pd.Series(calculate_ev_ebitda(info), index=df.index)
    new_columns['ev_ebitda_signal'] = create_signal(new_columns['ev_ebitda'], method='range', index=df.index)

    # Macroeconomic + AI Signals
    new_columns['nifty_trend'] = pd.Series(calculate_nifty_trend(), index=df.index)
    new_columns['nifty_trend_signal'] = new_columns['nifty_trend']
    new_columns['fii_dii_trend'] = pd.Series(calculate_fii_dii_trend(), index=df.index)
    new_columns['fii_dii_trend_signal'] = new_columns['fii_dii_trend']
    # Extra data columns
    for col in ['sectoral_index_trend', 'gdp_growth', 'cpi_inflation', 'rbi_repo_rate',
                'corp_earnings', 'put_call_ratio', 'india_vix', 'open_interest',
                'advance_decline_ratio', 'social_sentiment', 'retail_vs_institutional',
                'arima_signal', 'lstm_signal', 'rf_gb_prediction', 'cluster_signal',
                'rl_position_sizing']:
        new_columns[col] = pd.Series(info.get(col, np.nan), index=df.index)
        new_columns[f"{col}_signal"] = create_signal(new_columns[col], method='range', index=df.index)
    # Concatenate all new columns to the DataFrame at once
    new_df = pd.concat([pd.Series(v, index=df.index, name=k) for k, v in new_columns.items()], axis=1)
    df = pd.concat([df, new_df], axis=1)
    return df

def stock_data_with_signals(symbol, intervals=["1d", "15m"]):
    all_data = []
    for interval in intervals:
        period = "6mo" if interval == "1d" else "60d"
        print(f"Fetching {symbol} data for interval {interval}...")
        df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
        if df.empty:
            print(f"⚠️ No data found for interval: {interval}")
            continue

        # Format columns
        if isinstance(df.columns[0], tuple):
            df.columns = ['_'.join(map(str, col)).strip().lower().replace(" ", "_") for col in df.columns]
        else:
            df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

        if any("_" in col for col in df.columns):
            df.columns = [col.split("_")[0] for col in df.columns]

        if isinstance(df.index, pd.DatetimeIndex):
            df['timestamp'] = df.index.tz_localize('UTC').tz_convert('Asia/Kolkata') if df.index.tz is None else df.index.tz_convert('Asia/Kolkata')
            if interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
                df = df[(df['timestamp'].dt.time >= pd.to_datetime("09:15").time()) &
                        (df['timestamp'].dt.time <= pd.to_datetime("15:30").time())]
                if df.empty:
                    print(f"⚠️ No intraday data in market hours for {symbol} - {interval}.")
                    continue
        else:
            print(f"❌ Expected datetime index not found for {symbol} at {interval}.")
            continue

        info = yf.Ticker(symbol).info
        df = calculate_indicators(df, info)
        df['symbol'] = symbol
        df['interval'] = interval
        df = df.convert_dtypes()
        df = df.apply(lambda col: col.astype('float64') if col.dtype.name == 'Int64' else col)

        all_data.append(df)

    if not all_data:
        print("❌ No data collected.")
        return {"status": "error", "message": f"No data collected for any interval for symbol {symbol}."}

    final_df = pd.concat(all_data)
    final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]
    final_df.to_csv(f"{symbol.replace('.NS','')}_combine_signals.csv", index=True)
    print(f"✅ CSV saved for {symbol}.")

    upload_to_supabase(final_df, SUPABASE_TABLE)
    return {"status": "success", "message": f"Signals for {symbol} uploaded to Supabase"}

# --- Main execution block ---
if __name__ == "__main__":
    symbols_to_process = [
        "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
        "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
        "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
    ]
    intervals_to_use = ["1d", "15m"]

    for symbol in symbols_to_process:
        print(f"\n--- Processing {symbol} ---")
        result = stock_data_with_signals(symbol=symbol, intervals=intervals_to_use)
        print(f"Result for {symbol}: {result['message']}")