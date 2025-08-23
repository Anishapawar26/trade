# import yfinance as yf
# import pandas as pd
# import numpy as np
# import ta
# import json
# import requests
# import warnings
# from datetime import datetime, time
# import pytz
# import os 
# import json

# # Suppress warnings
# warnings.filterwarnings("ignore", category=FutureWarning, module="yfinance")
# warnings.filterwarnings("ignore", category=FutureWarning, module="ta.trend")
# # Supabase Configuration - ACTIVATED
# SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
# SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2lkb256YXBod3RtY2Z2b29oIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEc"
# SUPABASE_TABLE = "signals_recommendation"
# SUPABASE_HEADERS = {
#     "apikey": SUPABASE_API_KEY,
#     "Authorization": f"Bearer {SUPABASE_API_KEY}",
#     "Content-Type": "application/json",
#     "Prefer": "return=minimal" # Ensures minimal response for faster uploads
# }
# # Define the Indian Standard Timezone (IST)
# IST = pytz.timezone('Asia/Kolkata')
# # Utility Functions (these remain the same as your provided code)
# def create_signal(series, upper=None, lower=None, method='range', index=None):
#     """
#     Creates a signal (Low/Medium/High or Bullish/Bearish/Neutral) based on a series.
#     Args:
#         series (pd.Series or scalar): The data series to analyze.
#         upper (float, optional): Upper threshold for 'range' method. Not used for 'cross'.
#         lower (float, optional): Lower threshold for 'range' method. Not used for 'cross'.
#         method (str): 'range' for quantile-based signals, 'cross' for zero-cross signals.
#         index (pd.Index, optional): Index to use if series is a scalar.
#     Returns:
#         pd.Series: A series of signal strings.
#     """
#     # If the input is a scalar, convert it to a Series with the given index
#     if np.isscalar(series) or isinstance(series, (int, float, np.number)):
#         if index is None:
#             raise ValueError("Index must be provided for scalar inputs to create_signal")
#         series = pd.Series(series, index=index)
#     # Handle cases where the series is all NaN or has too few unique values for qcut
#     if series.isna().all() or series.nunique(dropna=True) <= 1:
#         return pd.Series(["Unknown"] * len(series), index=series.index)
#     if method == 'range':
#         try:
#             # Use qcut for range-based signals (Low, Medium, High)
#             return pd.qcut(series.rank(method='first'), q=3, labels=["Low", "Medium", "High"])
#         except ValueError:
#             # Fallback if qcut fails (e.g., not enough unique values)
#             return pd.Series(["Unknown"] * len(series), index=series.index)
#     elif method == 'cross':
#         # Use np.where for cross-based signals (Bullish, Bearish, Neutral)
#         return np.where(series > 0, "Bullish", np.where(series < 0, "Bearish", "Neutral"))
    
#     # Default to Unknown if method is not recognized
#     return pd.Series(["Unknown"] * len(series), index=series.index)
# def calculate_ev_ebitda(info):
#     """Calculates Enterprise Value to EBITDA ratio from stock info."""
#     try:
#         ev = info.get("enterpriseValue", np.nan)
#         ebitda = info.get("ebitda", np.nan)
#         return ev / ebitda if ev and ebitda else np.nan
#     except:
#         return np.nan
# def calculate_nifty_trend():
#     """Calculates Nifty 50 trend based on 20-day and 50-day moving averages."""
#     nifty = yf.Ticker("^NSEI")
#     hist = nifty.history(period="6mo")
#     if hist.empty:
#         return "Neutral"
#     ma20 = hist['Close'].rolling(20).mean().iloc[-1]
#     ma50 = hist['Close'].rolling(50).mean().iloc[-1]
#     return "Bullish" if ma20 > ma50 else "Bearish" if ma20 < ma50 else "Neutral"
# def calculate_fii_dii_trend():
#     """Calculates FII/DII trend (placeholder values used)."""
#     # In a real application, you would fetch actual FII/DII data.
#     fii_net, dii_net = 1450, -850 # Placeholder values
#     if fii_net > 0 and dii_net > 0: return "Strong Bullish"
#     if fii_net < 0 and dii_net < 0: return "Strong Bearish"
#     if fii_net > 0 and dii_net < 0: return "Bullish"
#     if fii_net < 0 and dii_net > 0: return "Bearish"
#     return "Neutral"
# def upload_to_supabase(df, table_name):
#     """
#     Uploads a pandas DataFrame to a Supabase table in chunks.
#     Args:
#         df (pd.DataFrame): The DataFrame to upload.
#         table_name (str): The name of the Supabase table.
#     """
#     url = f"{SUPABASE_URL}/rest/v1/{table_name}"
#     headers = SUPABASE_HEADERS # Use the global headers defined above
#     # Drop any truly duplicated columns (e.g., if concatenation created them)
#     df = df.loc[:, ~df.columns.duplicated()]
#     # Handle specific column types before upload
#     if 'adj' in df.columns:
#         df = df.drop(columns=['adj']) # Drop 'adj' if it exists (not in schema)
#     if 'volume' in df.columns:
#         try:
#             # Convert volume to integer, handling NaNs
#             df['volume'] = df['volume'].dropna().astype(int)
#         except Exception:
#             print("⚠️ Could not convert volume to int. Keeping as float.")
    
#     # Replace NaN values with None for Supabase compatibility
#     # Also replace inf/-inf with None for JSON compatibility
#     df = df.replace({np.nan: None, np.inf: None, -np.inf: None})
#     def safe_json(obj):
#         """Custom JSON serializer for pandas/numpy types."""
#         if isinstance(obj, (pd.Timestamp, np.datetime64)):
#             # Convert to ISO 8601 string with timezone info for Supabase
#             # This will include the timezone offset if the timestamp is timezone-aware
#             return pd.to_datetime(obj).isoformat()
#         elif isinstance(obj, (np.float64, np.float32, np.float16)):
#             # Handle float and ensure inf/-inf are None (already done by df.replace, but good fallback)
#             if np.isinf(obj) or np.isnan(obj):
#                 return None
#             return float(obj)
#         elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
#             return int(obj)
#         elif isinstance(obj, (np.bool_, bool)):
#             return bool(obj)
#         elif pd.isna(obj) or obj is None:
#             return None
#         # Fallback for other types, ensure it's a string
#         return str(obj)
#     chunk_size = 1000
#     total_rows = len(df)
#     for start in range(0, total_rows, chunk_size):
#         end = start + chunk_size
#         chunk = df.iloc[start:end]
        
#         # Drop rows that are entirely empty after NaN to None conversion
#         chunk = chunk.dropna(how='all')
#         if chunk.empty:
#             print(f"⚠️ Skipping rows {start}–{end}: all rows empty or dropped.")
#             continue
#         data = chunk.to_dict(orient="records")
#         if not data:
#             print(f"⚠️ Skipping rows {start}–{end}: empty JSON records after conversion.")
#             continue
#         print(f"🔄 Uploading rows {start}–{end}")
#         # DEBUG: Print first 2 records of the chunk data
#         if start == 0: 
#             print(f"DEBUG: First 2 records of chunk data for rows {start}-{end}: {data[:2]}")
#         try:
#             json_data = json.dumps(data, default=safe_json)
#             response = requests.post(url, headers=headers, data=json_data)
#             if response.status_code != 201:
#                 print(f"❌ Upload failed for rows {start}–{end}: {response.status_code} – {response.text}")
#             else:
#                 print(f"✅ Uploaded rows {start}–{min(end, total_rows)}")
#         except Exception as e:
#             print(f"❌ Exception during upload of rows {start}–{end}: {str(e)}")
# def calculate_indicators(df, info):
#     """
#     Calculates various technical and fundamental indicators and adds them to the DataFrame.
#     Args:
#         df (pd.DataFrame): The historical stock data (must contain 'open', 'high', 'low', 'close', 'volume').
#         info (dict): Dictionary containing fundamental information from yfinance.
#     Returns:
#         pd.DataFrame: The original DataFrame with added indicator columns.
#     """
#     # Ensure required columns are present for calculations
#     required_cols = ['open', 'high', 'low', 'close', 'adj_close', 'volume']
#     for col in required_cols:
#         if col not in df.columns:
#             raise ValueError(f"Missing required column '{col}' in DataFrame for indicator calculation.")
#     # Dictionary to collect all new indicator series
#     new_indicator_series = {}
#     # Moving Averages
#     new_indicator_series['sma_20'] = ta.trend.sma_indicator(df['close'], 20)
#     new_indicator_series['sma_20_signal'] = create_signal(df['close'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
#     new_indicator_series['ema_20'] = ta.trend.ema_indicator(df['close'], 20)
#     new_indicator_series['ema_20_signal'] = create_signal(new_indicator_series['ema_20'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
#     new_indicator_series['wma_20'] = df['close'].rolling(20).apply(lambda x: np.average(x, weights=range(1, 21)), raw=False)
#     new_indicator_series['wma_20_signal'] = create_signal(df['close'] - new_indicator_series['wma_20'], method='cross', index=df.index)
    
#     # TEMA calculation
#     ema1 = ta.trend.ema_indicator(df['close'], 20)
#     ema2 = ta.trend.ema_indicator(ema1, 20)
#     ema3 = ta.trend.ema_indicator(ema2, 20)
#     new_indicator_series['tema_20'] = (3 * ema1) - (3 * ema2) + ema3
#     new_indicator_series['tema_20_signal'] = create_signal(df['close'] - new_indicator_series['tema_20'], method='cross', index=df.index)
#     # Momentum Indicators
#     new_indicator_series['macd'] = ta.trend.macd_diff(df['close'])
#     new_indicator_series['macd_signal'] = create_signal(new_indicator_series['macd'], method='cross', index=df.index)
    
#     new_indicator_series['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
#     new_indicator_series['adx_signal'] = create_signal(new_indicator_series['adx'], 25, 20, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
#     new_indicator_series['sar_signal'] = create_signal(df['close'] - new_indicator_series['sar'], method='cross', index=df.index)
    
#     ich = ta.trend.IchimokuIndicator(df['high'], df['low'])
#     new_indicator_series['ichimoku_base_line'] = ich.ichimoku_base_line()
#     new_indicator_series['ichimoku_base_line_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_base_line'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_conversion'] = ich.ichimoku_conversion_line()
#     new_indicator_series['ichimoku_conversion_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_conversion'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_a'] = ich.ichimoku_a()
#     new_indicator_series['ichimoku_a_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_a'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_b'] = ich.ichimoku_b()
#     new_indicator_series['ichimoku_b_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_b'], method='cross', index=df.index)
    
#     new_indicator_series['rsi'] = ta.momentum.rsi(df['close'], 14)
#     new_indicator_series['rsi_signal'] = create_signal(new_indicator_series['rsi'], 70, 30, method='range', index=df.index) # Explicitly 'range'
    
#     stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
#     new_indicator_series['stoch_k'] = stoch.stoch()
#     new_indicator_series['stoch_k_signal'] = create_signal(new_indicator_series['stoch_k'], 80, 20, method='range', index=df.index) # Explicitly 'range'
#     new_indicator_series['stoch_d'] = stoch.stoch_signal()
#     new_indicator_series['stoch_d_signal'] = create_signal(new_indicator_series['stoch_d'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
#     new_indicator_series['willr_signal'] = create_signal(new_indicator_series['willr'], -20, -80, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['roc'] = ta.momentum.roc(df['close'], 12)
#     new_indicator_series['roc_signal'] = create_signal(new_indicator_series['roc'], method='cross', index=df.index)
#     # Volume Indicators
#     new_indicator_series['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['mfi_signal'] = create_signal(new_indicator_series['mfi'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
#     bb = ta.volatility.BollingerBands(df['close'])
#     new_indicator_series['bb_bbm'] = bb.bollinger_mavg()
#     new_indicator_series['bb_bbm_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbm'], method='cross', index=df.index)
#     new_indicator_series['bb_bbh'] = bb.bollinger_hband()
#     new_indicator_series['bb_bbh_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbh'], method='cross', index=df.index)
#     new_indicator_series['bb_bbl'] = bb.bollinger_lband()
#     new_indicator_series['bb_bbl_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbl'], method='cross', index=df.index)
    
#     new_indicator_series['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
#     new_indicator_series['atr_signal'] = create_signal(new_indicator_series['atr'], method='range', index=df.index)
    
#     new_indicator_series['stddev'] = df['close'].rolling(20).std()
#     new_indicator_series['stddev_signal'] = create_signal(new_indicator_series['stddev'], method='range', index=df.index)
    
#     new_indicator_series['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
#     new_indicator_series['obv_signal'] = create_signal(new_indicator_series['obv'].diff(), method='cross', index=df.index)
    
#     tp = (df['high'] + df['low'] + df['close']) / 3
#     new_indicator_series['vwap'] = (tp * df['volume']).cumsum() / df['volume'].cumsum()
#     new_indicator_series['vwap_signal'] = create_signal(df['close'] - new_indicator_series['vwap'], method='cross', index=df.index)
    
#     new_indicator_series['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['cmf_signal'] = create_signal(new_indicator_series['cmf'], method='range', index=df.index)
    
#     new_indicator_series['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['adl_signal'] = create_signal(new_indicator_series['adl'].diff(), method='cross', index=df.index)
#     # Other Technical Indicators
#     new_indicator_series['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
#     new_indicator_series['cci_signal'] = create_signal(new_indicator_series['cci'], 100, -100, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['pivot'] = (df['high'] + df['low'] + df['close']) / 3
#     new_indicator_series['pivot_signal'] = create_signal(df['close'] - new_indicator_series['pivot'], method='cross', index=df.index)
    
#     new_indicator_series['pp_r1'] = 2 * new_indicator_series['pivot'] - df['low']
#     new_indicator_series['pp_r1_signal'] = create_signal(df['close'] - new_indicator_series['pp_r1'], method='cross', index=df.index)
#     new_indicator_series['pp_s1'] = 2 * new_indicator_series['pivot'] - df['high']
#     new_indicator_series['pp_s1_signal'] = create_signal(df['close'] - new_indicator_series['pp_s1'], method='cross', index=df.index)
#     new_indicator_series['pp_r2'] = new_indicator_series['pivot'] + (df['high'] - df['low'])
#     new_indicator_series['pp_r2_signal'] = create_signal(df['close'] - new_indicator_series['pp_r2'], method='cross', index=df.index)
#     new_indicator_series['pp_s2'] = new_indicator_series['pivot'] - (df['high'] - df['low'])
#     new_indicator_series['pp_s2_signal'] = create_signal(df['close'] - new_indicator_series['pp_s2'], method='cross', index=df.index)
#     # Fundamental Indicators (using info dictionary)
#     new_indicator_series['p_e_ratio'] = df['close'] / info.get("trailingEps", np.nan)
#     new_indicator_series['p_e_ratio_signal'] = create_signal(new_indicator_series['p_e_ratio'], method='range', index=df.index)
    
#     new_indicator_series['eps'] = pd.Series(info.get("trailingEps", np.nan), index=df.index)
#     new_indicator_series['eps_signal'] = create_signal(new_indicator_series['eps'], method='range', index=df.index)
    
#     new_indicator_series['p_b_ratio'] = df['close'] / info.get("bookValue", np.nan)
#     new_indicator_series['p_b_ratio_signal'] = create_signal(new_indicator_series['p_b_ratio'], method='range', index=df.index)
    
#     new_indicator_series['dividend_yield'] = pd.Series(info.get("dividendYield", 0) * 100, index=df.index)
#     new_indicator_series['dividend_yield_signal'] = create_signal(new_indicator_series['dividend_yield'], method='range', index=df.index)
    
#     new_indicator_series['roe'] = pd.Series(info.get("returnOnEquity", np.nan), index=df.index)
#     new_indicator_series['roe_signal'] = create_signal(new_indicator_series['roe'], method='range', index=df.index)
    
#     new_indicator_series['roce'] = pd.Series(info.get("returnOnCapitalEmployed", np.nan), index=df.index)
#     new_indicator_series['roce_signal'] = create_signal(new_indicator_series['roce'], method='range', index=df.index)
    
#     new_indicator_series['revenue_growth'] = pd.Series(info.get("revenueGrowth", np.nan) * 100, index=df.index)
#     new_indicator_series['revenue_growth_signal'] = create_signal(new_indicator_series['revenue_growth'], method='range', index=df.index)
    
#     new_indicator_series['net_profit_margin'] = pd.Series(info.get("netMargins", np.nan) * 100, index=df.index)
#     new_indicator_series['net_profit_margin_signal'] = create_signal(new_indicator_series['net_profit_margin'], method='range', index=df.index)
    
#     new_indicator_series['de_ratio'] = pd.Series(info.get("debtToEquity", np.nan), index=df.index)
#     new_indicator_series['de_ratio_signal'] = create_signal(new_indicator_series['de_ratio'], method='range', index=df.index)
    
#     new_indicator_series['current_ratio'] = pd.Series(info.get("currentRatio", np.nan), index=df.index)
#     new_indicator_series['current_ratio_signal'] = create_signal(new_indicator_series['current_ratio'], method='range', index=df.index)
    
#     new_indicator_series['interest_coverage_ratio'] = pd.Series(info.get("ebitdaMargins", np.nan), index=df.index)
#     new_indicator_series['interest_coverage_ratio_signal'] = create_signal(new_indicator_series['interest_coverage_ratio'], method='range', index=df.index)
    
#     new_indicator_series['ev_ebitda'] = pd.Series(calculate_ev_ebitda(info), index=df.index)
#     new_indicator_series['ev_ebitda_signal'] = create_signal(new_indicator_series['ev_ebitda'], method='range', index=df.index)
#     # Macro & Sentiment Indicators (placeholders in info)
#     new_indicator_series['nifty_trend'] = pd.Series(calculate_nifty_trend(), index=df.index)
#     new_indicator_series['nifty_trend_signal'] = new_indicator_series['nifty_trend'] # This is a direct copy of categorical trend
    
#     new_indicator_series['fii_dii_trend'] = pd.Series(calculate_fii_dii_trend(), index=df.index)
#     new_indicator_series['fii_dii_trend_signal'] = new_indicator_series['fii_dii_trend'] # Direct copy
#     # Additional placeholder columns from info
#     for col in ['sectoral_index_trend', 'gdp_growth', 'cpi_inflation', 'rbi_repo_rate',
#                 'corp_earnings', 'put_call_ratio', 'india_vix', 'open_interest',
#                 'advance_decline_ratio', 'social_sentiment', 'retail_vs_institutional',
#                 'arima_signal', 'lstm_signal', 'rf_gb_prediction', 'cluster_signal',
#                 'rl_position_sizing']:
#         val = info.get(col, np.nan)
#         # Create a Series from the scalar value, ensuring it has the correct index
#         series_val = pd.Series(val, index=df.index)
#         new_indicator_series[col] = series_val
        
#         # Only create signal if the series is not all NaN and has unique values
#         if not pd.isna(series_val).all() and series_val.nunique(dropna=True) > 1:
#             new_indicator_series[f"{col}_signal"] = create_signal(series_val, method='range', index=df.index)
#         else:
#             new_indicator_series[f"{col}_signal"] = pd.Series(["Unknown"] * len(df), index=df.index)
#     # Create the indicators_df from the collected series in one go
#     indicators_df = pd.DataFrame(new_indicator_series)
#     # Concatenate the original DataFrame with the newly calculated indicators
#     # This ensures no duplication of original columns like 'close'
#     df = pd.concat([df, indicators_df], axis=1)
#     return df
# def generate_overall_signal(df):
#     """
#     Generates an overall Buy/Sell/Hold signal based on the analysis of all other signals.
#     Args:
#         df (pd.DataFrame): DataFrame containing all stock data and signals.
#     Returns:
#         pd.Series: A Series with 'Buy', 'Sell', or 'Hold' for each row.
#     """
#     # Define signal columns to consider for overall signal generation
#     signal_columns = [col for col in df.columns if col.endswith('_signal') and col != 'overall_signal']
#     overall_signals = []
#     for index, row in df.iterrows():
#         score = 0
#         for signal_col in signal_columns:
#             value = row.get(signal_col, 'Unknown')
#             if value in ['Bullish', 'High', 'Strong Bullish']:
#                 score += 1
#             elif value in ['Bearish', 'Low', 'Strong Bearish']:
#                 score -= 1
        
#         # Determine overall signal based on score
#         if score > 5: # Threshold for "Buy"
#             overall_signals.append("Buy")
#         elif score < -5: # Threshold for "Sell"
#             overall_signals.append("Sell")
#         else:
#             overall_signals.append("Hold")
    
#     return pd.Series(overall_signals, index=df.index)
# # Main function to fetch and process data
# def fetch_and_process_data(symbol, intervals):
#     all_data = []
#     # Try to load data from CSV first
#     try:
#         csv_file_name = f"{symbol.replace('.NS','')}stock_signals.csv"
#         if os.path.exists(csv_file_name):
#             df_from_csv = pd.read_csv(csv_file_name, index_col=False, parse_dates=['timestamp']) # index_col=False to not use first column as index
#             print(f"✅ Loaded data from CSV: {csv_file_name}")
#             # Process timestamps for loaded CSV data
#             if 'timestamp' in df_from_csv.columns:
#                 df_from_csv['timestamp'] = pd.to_datetime(df_from_csv['timestamp'])
#                 # Localize to UTC if naive, then convert to Asia/Kolkata
#                 df_from_csv['timestamp'] = df_from_csv['timestamp'].dt.tz_localize('UTC').dt.tz_convert(IST) if df_from_csv['timestamp'].dt.tz is None else df_from_csv['timestamp'].dt.tz_convert(IST)
#             else:
#                 # Fallback if timestamp column is missing (shouldn't happen with index=False)
#                 print("⚠️ 'timestamp' column not found in CSV after loading. This might indicate an issue with CSV saving/loading.")
#             # Apply 15:30:00 timestamp to 1d data loaded from CSV
#             df_1d_csv = df_from_csv[df_from_csv['interval'] == '1d'].copy()
#             if not df_1d_csv.empty:
#                 market_close_time_obj = time(15, 30, 0)
#                 df_1d_csv['timestamp'] = df_1d_csv['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
#                 # Add the new 'candle_time' column for 1d data
#                 df_1d_csv['candle_time'] = df_1d_csv['timestamp'].dt.strftime('%H:%M:%S')
#                 print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for loaded CSV data of {symbol}.")
#                 all_data.append(df_1d_csv)
#             # Filter 15m data loaded from CSV to market hours
#             df_15m_csv = df_from_csv[df_from_csv['interval'] == '15m'].copy()
#             if not df_15m_csv.empty:
#                 market_start_time_obj = time(9, 15, 0)
#                 market_close_time_obj = time(15, 30, 0)
#                 df_15m_csv = df_15m_csv[(df_15m_csv['timestamp'].dt.time >= market_start_time_obj) &
#                                          (df_15m_csv['timestamp'].dt.time <= market_close_time_obj)]
#                 if not df_15m_csv.empty:
#                     # Add the new 'candle_time' column for 15m data
#                     df_15m_csv['candle_time'] = df_15m_csv['timestamp'].dt.strftime('%H:%M:%S')
#                     print(f"✅ Loaded and filtered 15m data from CSV for {symbol}")
#                     all_data.append(df_15m_csv)
#                 else:
#                     print(f"⚠️ 15m data from CSV for {symbol} was empty after filtering to market hours.")
#         else:
#             print(f"⚠️ CSV file not found: {csv_file_name}. Fetching fresh data for {symbol}...")
        
#     except Exception as e:
#         print(f"❌ Error loading CSV: {e}. Fetching fresh data for {symbol}...")
#         all_data = [] # Clear all_data to force fresh download
#     # Determine which intervals still need to be fetched
#     fetched_intervals = {df_item['interval'].iloc[0] for df_item in all_data} if all_data else set()
#     for interval in intervals:
#         if interval in fetched_intervals:
#             print(f"Skipping {interval} data fetch as it was loaded from CSV.")
#             continue
#         period = "6mo" if interval == "1d" else "60d" # Period for yfinance download
#         print(f"Fetching {symbol} data for interval {interval}...")
        
#         # Download data from yfinance
#         df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
        
#         if df.empty:
#             print(f"⚠️ No data found for interval: {interval}. Skipping.")
#             continue
        
#         # Standardize column names: convert to lowercase, replace spaces with underscores
#         new_cols = []
#         for col in df.columns:
#             if isinstance(col, tuple):
#                 col_name = col[0].strip().lower().replace(" ", "_")
#             else:
#                 col_name = col.strip().lower().replace(" ", "_")
#             new_cols.append(col_name)
#         df.columns = new_cols
#         if 'close' not in df.columns:
#             print(f"❌ 'close' column not found in downloaded data for {symbol} at interval {interval}. Skipping.")
#             continue
#         # Handle timestamp and timezone conversion
#         if isinstance(df.index, pd.DatetimeIndex):
#             # Localize to UTC if naive, then convert to Asia/Kolkata
#             df['timestamp'] = df.index.tz_localize('UTC').tz_convert(IST) if df.index.tz is None else df.index.tz_convert(IST)
            
#             # Specific handling for 1d data to set timestamp to 15:30:00 IST
#             if interval == '1d':
#                 market_close_time_obj = time(15, 30, 0)
#                 # Create a new datetime object with the date from the original timestamp and the desired time in IST
#                 df['timestamp'] = df['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
#                 print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for {symbol}.")
#             # Filter intraday data to market hours if applicable
#             elif interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
#                 market_start_time_obj = time(9, 15, 0)
#                 market_close_time_obj = time(15, 30, 0)
#                 df = df[(df['timestamp'].dt.time >= market_start_time_obj) &
#                         (df['timestamp'].dt.time <= market_close_time_obj)]
#                 if df.empty:
#                     print(f"⚠️ No intraday data available in market hours (09:15–15:30) for {symbol}. Skipping interval.")
#                     continue
#         else:
#             print(f"❌ Expected datetime index not found for {symbol} at interval {interval}. Skipping.")
#             continue
        
#         # Add the new 'candle_time' column
#         df['candle_time'] = df['timestamp'].dt.strftime('%H:%M:%S')
#         # Fetch stock info (fundamental data)
#         ticker_obj = yf.Ticker(symbol)
#         info = ticker_obj.info # Fetch info once per symbol
        
#         # Calculate indicators and add them to the DataFrame
#         df = calculate_indicators(df, info)
        
#         # Add symbol and interval columns
#         df['symbol'] = symbol
#         df['interval'] = interval
#         # Add the new overall_signal column
#         df['overall_signal'] = generate_overall_signal(df)
        
#         # Convert data types for better Supabase compatibility
#         df = df.convert_dtypes()
#         for col in df.columns:
#             if df[col].dtype.name == 'Int64': # Pandas nullable integer type
#                 df[col] = df[col].astype('float64')
        
#         all_data.append(df)
    
#     # Process and save data if any was collected
#     if not all_data:
#         print("❌ No data collected for any interval. Aborting.")
#     else:
#         final_df = pd.concat(all_data)
        
#         # Remove any potential duplicate columns (like '_signal_signal')
#         final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]
        
#         # --- Prepare DataFrame for CSV saving ---
#         # Create a copy to remove timezone info for CSV, while keeping original for Supabase
#         df_for_csv = final_df.copy()
#         # Remove timezone information before saving to CSV for simpler storage
#         # The time is already correctly set to IST 15:30:00 or filtered for intraday
#         df_for_csv['timestamp'] = df_for_csv['timestamp'].dt.tz_localize(None)
#         # Save to CSV, removing the index column
#         df_for_csv.to_csv(f"{symbol.replace('.NS','')}signalrecommendationdata.csv", index=False)
#         print("✅ Combined CSV saved (without index).")
        
#         # --- Upload to Supabase - ACTIVATED ---
#         # No need to drop 'candle_time' or 'overall_signal' here anymore
#         # as they are assumed to be added to the Supabase schema.
#         df_for_supabase = final_df.copy() # Make a copy for Supabase upload
        
#         # The 'df_for_supabase' still has timezone-aware timestamps (IST) which is good for timestamptz
#         upload_to_supabase(df_for_supabase, SUPABASE_TABLE)
#         print("✅ Data uploaded to Supabase.")
        
#         # Removed recommendation generation and printing as per user request
# # if __name__ == "__main__":
# #     symbol = "ADANIENT.NS"
# #     intervals = ["1d", "15m"] 
# #     fetch_and_process_data(symbol, intervals)

# def stock_signal(symbol="ADANIENT.NS", intervals=["1d", "15m"]):
#     return fetch_and_process_data(symbol, intervals)











# import yfinance as yf
# import pandas as pd
# import numpy as np
# import ta
# import json
# import requests
# import warnings
# from datetime import datetime, time
# import pytz
# import os 
# import json

# # Suppress warnings
# warnings.filterwarnings("ignore", category=FutureWarning, module="yfinance")
# warnings.filterwarnings("ignore", category=FutureWarning, module="ta.trend")

# # Supabase Configuration - ACTIVATED
# SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
# SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2idonzaphwtmcfvoohIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEh"
# SUPABASE_TABLE = "signals_recommendation"
# SUPABASE_HEADERS = {
#     "apikey": SUPABASE_API_KEY,
#     "Authorization": f"Bearer {SUPABASE_API_KEY}",
#     "Content-Type": "application/json",
#     "Prefer": "return=minimal" # Ensures minimal response for faster uploads
# }

# # Define the Indian Standard Timezone (IST)
# IST = pytz.timezone('Asia/Kolkata')

# # Utility Functions (these remain the same as your provided code)
# def create_signal(series, upper=None, lower=None, method='range', index=None):
#     """
#     Creates a signal (Low/Medium/High or Bullish/Bearish/Neutral) based on a series.
#     Args:
#         series (pd.Series or scalar): The data series to analyze.
#         upper (float, optional): Upper threshold for 'range' method. Not used for 'cross'.
#         lower (float, optional): Lower threshold for 'range' method. Not used for 'cross'.
#         method (str): 'range' for quantile-based signals, 'cross' for zero-cross signals.
#         index (pd.Index, optional): Index to use if series is a scalar.
#     Returns:
#         pd.Series: A series of signal strings.
#     """
#     # If the input is a scalar, convert it to a Series with the given index
#     if np.isscalar(series) or isinstance(series, (int, float, np.number)):
#         if index is None:
#             raise ValueError("Index must be provided for scalar inputs to create_signal")
#         series = pd.Series(series, index=index)
    
#     # Handle cases where the series is all NaN or has too few unique values for qcut
#     if series.isna().all() or series.nunique(dropna=True) <= 1:
#         return pd.Series(["Unknown"] * len(series), index=series.index)

#     if method == 'range':
#         try:
#             # Use qcut for range-based signals (Low, Medium, High)
#             # rank(method='first') helps handle ties for qcut
#             return pd.qcut(series.rank(method='first'), q=3, labels=["Low", "Medium", "High"])
#         except ValueError:
#             # Fallback if qcut fails (e.g., not enough unique values)
#             return pd.Series(["Unknown"] * len(series), index=series.index)
#     elif method == 'cross':
#         # Use np.where for cross-based signals (Bullish, Bearish, Neutral)
#         return np.where(series > 0, "Bullish", np.where(series < 0, "Bearish", "Neutral"))
    
#     # Default to Unknown if method is not recognized
#     return pd.Series(["Unknown"] * len(series), index=series.index)

# def calculate_ev_ebitda(info):
#     """Calculates Enterprise Value to EBITDA ratio from stock info."""
#     try:
#         ev = info.get("enterpriseValue", np.nan)
#         ebitda = info.get("ebitda", np.nan)
#         return ev / ebitda if ev and ebitda else np.nan
#     except:
#         return np.nan

# def calculate_nifty_trend():
#     """Calculates Nifty 50 trend based on 20-day and 50-day moving averages."""
#     nifty = yf.Ticker("^NSEI")
#     hist = nifty.history(period="6mo")
#     if hist.empty:
#         return "Neutral"
#     ma20 = hist['Close'].rolling(20).mean().iloc[-1]
#     ma50 = hist['Close'].rolling(50).mean().iloc[-1]
#     return "Bullish" if ma20 > ma50 else "Bearish" if ma20 < ma50 else "Neutral"

# def calculate_fii_dii_trend():
#     """Calculates FII/DII trend (placeholder values used)."""
#     # In a real application, you would fetch actual FII/DII data.
#     fii_net, dii_net = 1450, -850 # Placeholder values
#     if fii_net > 0 and dii_net > 0: return "Strong Bullish"
#     if fii_net < 0 and dii_net < 0: return "Strong Bearish"
#     if fii_net > 0 and dii_net < 0: return "Bullish"
#     if fii_net < 0 and dii_net > 0: return "Bearish"
#     return "Neutral"

# def upload_to_supabase(df, table_name):
#     """
#     Uploads a pandas DataFrame to a Supabase table in chunks.
#     Args:
#         df (pd.DataFrame): The DataFrame to upload.
#         table_name (str): The name of the Supabase table.
#     """
#     url = f"{SUPABASE_URL}/rest/v1/{table_name}"
#     headers = SUPABASE_HEADERS # Use the global headers defined above

#     # Drop any truly duplicated columns (e.g., if concatenation created them)
#     df = df.loc[:, ~df.columns.duplicated()]

#     # Handle specific column types before upload
#     if 'adj' in df.columns:
#         df = df.drop(columns=['adj']) # Drop 'adj' if it exists (not in schema)
#     if 'volume' in df.columns:
#         try:
#             # Convert volume to integer, handling NaNs
#             df['volume'] = df['volume'].dropna().astype(int)
#         except Exception:
#             print("⚠️ Could not convert volume to int. Keeping as float.")
    
#     # Replace NaN values with None for Supabase compatibility
#     # Also replace inf/-inf with None for JSON compatibility
#     df = df.replace({np.nan: None, np.inf: None, -np.inf: None})

#     def safe_json(obj):
#         """Custom JSON serializer for pandas/numpy types."""
#         if isinstance(obj, (pd.Timestamp, np.datetime64)):
#             # Convert to ISO 8601 string with timezone info for Supabase
#             # This will include the timezone offset if the timestamp is timezone-aware
#             return pd.to_datetime(obj).isoformat()
#         elif isinstance(obj, (np.float64, np.float32, np.float16)):
#             # Handle float and ensure inf/-inf are None (already done by df.replace, but good fallback)
#             if np.isinf(obj) or np.isnan(obj):
#                 return None
#             return float(obj)
#         elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
#             return int(obj)
#         elif isinstance(obj, (np.bool_, bool)):
#             return bool(obj)
#         elif pd.isna(obj) or obj is None:
#             return None
#         # Fallback for other types, ensure it's a string
#         return str(obj)

#     chunk_size = 1000
#     total_rows = len(df)
#     for start in range(0, total_rows, chunk_size):
#         end = start + chunk_size
#         chunk = df.iloc[start:end]
        
#         # Drop rows that are entirely empty after NaN to None conversion
#         chunk = chunk.dropna(how='all')
#         if chunk.empty:
#             print(f"⚠️ Skipping rows {start}–{end}: all rows empty or dropped.")
#             continue

#         data = chunk.to_dict(orient="records")
#         if not data:
#             print(f"⚠️ Skipping rows {start}–{end}: empty JSON records after conversion.")
#             continue

#         print(f"🔄 Uploading rows {start}–{end}")
#         # DEBUG: Print first 2 records of the chunk data
#         if start == 0: 
#             print(f"DEBUG: First 2 records of chunk data for rows {start}-{end}: {data[:2]}")
#         try:
#             json_data = json.dumps(data, default=safe_json)
#             response = requests.post(url, headers=headers, data=json_data)
#             if response.status_code != 201:
#                 print(f"❌ Upload failed for rows {start}–{end}: {response.status_code} – {response.text}")
#             else:
#                 print(f"✅ Uploaded rows {start}–{min(end, total_rows)}")
#         except Exception as e:
#             print(f"❌ Exception during upload of rows {start}–{end}: {str(e)}")

# def calculate_indicators(df, info):
#     """
#     Calculates various technical and fundamental indicators and adds them to the DataFrame.
#     Args:
#         df (pd.DataFrame): The historical stock data (must contain 'open', 'high', 'low', 'close', 'volume').
#         info (dict): Dictionary containing fundamental information from yfinance.
#     Returns:
#         pd.DataFrame: The original DataFrame with added indicator columns.
#     """
#     # Ensure required columns are present for calculations
#     required_cols = ['open', 'high', 'low', 'close', 'adj_close', 'volume']
#     for col in required_cols:
#         if col not in df.columns:
#             raise ValueError(f"Missing required column '{col}' in DataFrame for indicator calculation.")

#     # Dictionary to collect all new indicator series
#     new_indicator_series = {}

#     # Moving Averages
#     new_indicator_series['sma_20'] = ta.trend.sma_indicator(df['close'], 20)
#     new_indicator_series['sma_20_signal'] = create_signal(df['close'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
#     new_indicator_series['ema_20'] = ta.trend.ema_indicator(df['close'], 20)
#     new_indicator_series['ema_20_signal'] = create_signal(new_indicator_series['ema_20'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
#     new_indicator_series['wma_20'] = df['close'].rolling(20).apply(lambda x: np.average(x, weights=range(1, 21)), raw=False)
#     new_indicator_series['wma_20_signal'] = create_signal(df['close'] - new_indicator_series['wma_20'], method='cross', index=df.index)
    
#     # TEMA calculation
#     ema1 = ta.trend.ema_indicator(df['close'], 20)
#     ema2 = ta.trend.ema_indicator(ema1, 20)
#     ema3 = ta.trend.ema_indicator(ema2, 20)
#     new_indicator_series['tema_20'] = (3 * ema1) - (3 * ema2) + ema3
#     new_indicator_series['tema_20_signal'] = create_signal(df['close'] - new_indicator_series['tema_20'], method='cross', index=df.index)

#     # Momentum Indicators
#     new_indicator_series['macd'] = ta.trend.macd_diff(df['close'])
#     new_indicator_series['macd_signal'] = create_signal(new_indicator_series['macd'], method='cross', index=df.index)
    
#     new_indicator_series['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
#     new_indicator_series['adx_signal'] = create_signal(new_indicator_series['adx'], 25, 20, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
#     new_indicator_series['sar_signal'] = create_signal(df['close'] - new_indicator_series['sar'], method='cross', index=df.index)
    
#     ich = ta.trend.IchimokuIndicator(df['high'], df['low'])
#     new_indicator_series['ichimoku_base_line'] = ich.ichimoku_base_line()
#     new_indicator_series['ichimoku_base_line_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_base_line'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_conversion'] = ich.ichimoku_conversion_line()
#     new_indicator_series['ichimoku_conversion_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_conversion'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_a'] = ich.ichimoku_a()
#     new_indicator_series['ichimoku_a_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_a'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_b'] = ich.ichimoku_b()
#     new_indicator_series['ichimoku_b_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_b'], method='cross', index=df.index)
    
#     new_indicator_series['rsi'] = ta.momentum.rsi(df['close'], 14)
#     new_indicator_series['rsi_signal'] = create_signal(new_indicator_series['rsi'], 70, 30, method='range', index=df.index) # Explicitly 'range'
    
#     stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
#     new_indicator_series['stoch_k'] = stoch.stoch()
#     new_indicator_series['stoch_k_signal'] = create_signal(new_indicator_series['stoch_k'], 80, 20, method='range', index=df.index) # Explicitly 'range'
#     new_indicator_series['stoch_d'] = stoch.stoch_signal()
#     new_indicator_series['stoch_d_signal'] = create_signal(new_indicator_series['stoch_d'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
#     new_indicator_series['willr_signal'] = create_signal(new_indicator_series['willr'], -20, -80, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['roc'] = ta.momentum.roc(df['close'], 12)
#     new_indicator_series['roc_signal'] = create_signal(new_indicator_series['roc'], method='cross', index=df.index)

#     # Volume Indicators
#     new_indicator_series['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['mfi_signal'] = create_signal(new_indicator_series['mfi'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
#     bb = ta.volatility.BollingerBands(df['close'])
#     new_indicator_series['bb_bbm'] = bb.bollinger_mavg()
#     new_indicator_series['bb_bbm_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbm'], method='cross', index=df.index)
#     new_indicator_series['bb_bbh'] = bb.bollinger_hband()
#     new_indicator_series['bb_bbh_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbh'], method='cross', index=df.index)
#     new_indicator_series['bb_bbl'] = bb.bollinger_lband()
#     new_indicator_series['bb_bbl_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbl'], method='cross', index=df.index)
    
#     new_indicator_series['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
#     new_indicator_series['atr_signal'] = create_signal(new_indicator_series['atr'], method='range', index=df.index)
    
#     new_indicator_series['stddev'] = df['close'].rolling(20).std()
#     new_indicator_series['stddev_signal'] = create_signal(new_indicator_series['stddev'], method='range', index=df.index)
    
#     new_indicator_series['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
#     new_indicator_series['obv_signal'] = create_signal(new_indicator_series['obv'].diff(), method='cross', index=df.index)
    
#     tp = (df['high'] + df['low'] + df['close']) / 3
#     new_indicator_series['vwap'] = (tp * df['volume']).cumsum() / df['volume'].cumsum()
#     new_indicator_series['vwap_signal'] = create_signal(df['close'] - new_indicator_series['vwap'], method='cross', index=df.index)
    
#     new_indicator_series['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['cmf_signal'] = create_signal(new_indicator_series['cmf'], method='range', index=df.index)
    
#     new_indicator_series['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['adl_signal'] = create_signal(new_indicator_series['adl'].diff(), method='cross', index=df.index)

#     # Other Technical Indicators
#     new_indicator_series['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
#     new_indicator_series['cci_signal'] = create_signal(new_indicator_series['cci'], 100, -100, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['pivot'] = (df['high'] + df['low'] + df['close']) / 3
#     new_indicator_series['pivot_signal'] = create_signal(df['close'] - new_indicator_series['pivot'], method='cross', index=df.index)
    
#     new_indicator_series['pp_r1'] = 2 * new_indicator_series['pivot'] - df['low']
#     new_indicator_series['pp_r1_signal'] = create_signal(df['close'] - new_indicator_series['pp_r1'], method='cross', index=df.index)
#     new_indicator_series['pp_s1'] = 2 * new_indicator_series['pivot'] - df['high']
#     new_indicator_series['pp_s1_signal'] = create_signal(df['close'] - new_indicator_series['pp_s1'], method='cross', index=df.index)
#     new_indicator_series['pp_r2'] = new_indicator_series['pivot'] + (df['high'] - df['low'])
#     new_indicator_series['pp_r2_signal'] = create_signal(df['close'] - new_indicator_series['pp_r2'], method='cross', index=df.index)
#     new_indicator_series['pp_s2'] = new_indicator_series['pivot'] - (df['high'] - df['low'])
#     new_indicator_series['pp_s2_signal'] = create_signal(df['close'] - new_indicator_series['pp_s2'], method='cross', index=df.index)

#     # Fundamental Indicators (using info dictionary)
#     new_indicator_series['p_e_ratio'] = df['close'] / info.get("trailingEps", np.nan)
#     new_indicator_series['p_e_ratio_signal'] = create_signal(new_indicator_series['p_e_ratio'], method='range', index=df.index)
    
#     new_indicator_series['eps'] = pd.Series(info.get("trailingEps", np.nan), index=df.index)
#     new_indicator_series['eps_signal'] = create_signal(new_indicator_series['eps'], method='range', index=df.index)
    
#     new_indicator_series['p_b_ratio'] = df['close'] / info.get("bookValue", np.nan)
#     new_indicator_series['p_b_ratio_signal'] = create_signal(new_indicator_series['p_b_ratio'], method='range', index=df.index)
    
#     new_indicator_series['dividend_yield'] = pd.Series(info.get("dividendYield", 0) * 100, index=df.index)
#     new_indicator_series['dividend_yield_signal'] = create_signal(new_indicator_series['dividend_yield'], method='range', index=df.index)
    
#     new_indicator_series['roe'] = pd.Series(info.get("returnOnEquity", np.nan), index=df.index)
#     new_indicator_series['roe_signal'] = create_signal(new_indicator_series['roe'], method='range', index=df.index)
    
#     new_indicator_series['roce'] = pd.Series(info.get("returnOnCapitalEmployed", np.nan), index=df.index)
#     new_indicator_series['roce_signal'] = create_signal(new_indicator_series['roce'], method='range', index=df.index)
    
#     new_indicator_series['revenue_growth'] = pd.Series(info.get("revenueGrowth", np.nan) * 100, index=df.index)
#     new_indicator_series['revenue_growth_signal'] = create_signal(new_indicator_series['revenue_growth'], method='range', index=df.index)
    
#     new_indicator_series['net_profit_margin'] = pd.Series(info.get("netMargins", np.nan) * 100, index=df.index)
#     new_indicator_series['net_profit_margin_signal'] = create_signal(new_indicator_series['net_profit_margin'], method='range', index=df.index)
    
#     new_indicator_series['de_ratio'] = pd.Series(info.get("debtToEquity", np.nan), index=df.index)
#     new_indicator_series['de_ratio_signal'] = create_signal(new_indicator_series['de_ratio'], method='range', index=df.index)
    
#     new_indicator_series['current_ratio'] = pd.Series(info.get("currentRatio", np.nan), index=df.index)
#     new_indicator_series['current_ratio_signal'] = create_signal(new_indicator_series['current_ratio'], method='range', index=df.index)
    
#     new_indicator_series['interest_coverage_ratio'] = pd.Series(info.get("ebitdaMargins", np.nan), index=df.index)
#     new_indicator_series['interest_coverage_ratio_signal'] = create_signal(new_indicator_series['interest_coverage_ratio'], method='range', index=df.index)
    
#     new_indicator_series['ev_ebitda'] = pd.Series(calculate_ev_ebitda(info), index=df.index)
#     new_indicator_series['ev_ebitda_signal'] = create_signal(new_indicator_series['ev_ebitda'], method='range', index=df.index)

#     # Macro & Sentiment Indicators (placeholders in info)
#     new_indicator_series['nifty_trend'] = pd.Series(calculate_nifty_trend(), index=df.index)
#     new_indicator_series['nifty_trend_signal'] = new_indicator_series['nifty_trend'] # This is a direct copy of categorical trend
    
#     new_indicator_series['fii_dii_trend'] = pd.Series(calculate_fii_dii_trend(), index=df.index)
#     new_indicator_series['fii_dii_trend_signal'] = new_indicator_series['fii_dii_trend'] # Direct copy

#     # Additional placeholder columns from info
#     for col in ['sectoral_index_trend', 'gdp_growth', 'cpi_inflation', 'rbi_repo_rate',
#                 'corp_earnings', 'put_call_ratio', 'india_vix', 'open_interest',
#                 'advance_decline_ratio', 'social_sentiment', 'retail_vs_institutional',
#                 'arima_signal', 'lstm_signal', 'rf_gb_prediction', 'cluster_signal',
#                 'rl_position_sizing']:
#         val = info.get(col, np.nan)
#         # Create a Series from the scalar value, ensuring it has the correct index
#         series_val = pd.Series(val, index=df.index)
#         new_indicator_series[col] = series_val
        
#         # Only create signal if the series is not all NaN and has unique values
#         if not pd.isna(series_val).all() and series_val.nunique(dropna=True) > 1:
#             new_indicator_series[f"{col}_signal"] = create_signal(series_val, method='range', index=df.index)
#         else:
#             new_indicator_series[f"{col}_signal"] = pd.Series(["Unknown"] * len(df), index=df.index)

#     # Create the indicators_df from the collected series in one go
#     indicators_df = pd.DataFrame(new_indicator_series)
    
#     # Concatenate the original DataFrame with the newly calculated indicators
#     # This ensures no duplication of original columns like 'close'
#     df = pd.concat([df, indicators_df], axis=1)
#     return df

# def generate_overall_signal(df):
#     """
#     Generates an overall Buy/Sell/Hold signal based on the analysis of all other signals.
#     Args:
#         df (pd.DataFrame): DataFrame containing all stock data and signals.
#     Returns:
#         pd.Series: A Series with 'Buy', 'Sell', or 'Hold' for each row.
#     """
#     # Define signal columns to consider for overall signal generation
#     signal_columns = [col for col in df.columns if col.endswith('_signal') and col != 'overall_signal']
#     overall_signals = []
#     for index, row in df.iterrows():
#         score = 0
#         for signal_col in signal_columns:
#             value = row.get(signal_col, 'Unknown')
#             if value in ['Bullish', 'High', 'Strong Bullish']:
#                 score += 1
#             elif value in ['Bearish', 'Low', 'Strong Bearish']:
#                 score -= 1
        
#         # Determine overall signal based on score
#         if score > 5: # Threshold for "Buy"
#             overall_signals.append("Buy")
#         elif score < -5: # Threshold for "Sell"
#             overall_signals.append("Sell")
#         else:
#             overall_signals.append("Hold")
    
#     return pd.Series(overall_signals, index=df.index)

# def calculate_recommendation_prices(df):
#     """
#     Calculates entry, exit, and target prices based on the overall_signal for the latest data point.
#     Args:
#         df (pd.DataFrame): DataFrame containing stock data and overall_signal.
#     Returns:
#         pd.DataFrame: Original DataFrame with 'entry_price', 'exit_price', 'target_price' columns added.
#     """
#     # Initialize new columns with None
#     df['entry_price'] = None
#     df['exit_price'] = None
#     df['target_price'] = None

#     if df.empty:
#         return df

#     # Get the last row for recommendation
#     last_row_index = df.index[-1]
#     last_close = df.loc[last_row_index, 'close']
#     overall_signal = df.loc[last_row_index, 'overall_signal']

#     if overall_signal == 'Buy':
#         df.loc[last_row_index, 'entry_price'] = round(last_close, 2)
#         df.loc[last_row_index, 'target_price'] = round(last_close * 1.10, 2)  # 10% upside target
#         df.loc[last_row_index, 'exit_price'] = round(last_close * 0.95, 2)   # 5% stop loss
#     elif overall_signal == 'Sell':
#         # For a 'Sell' signal, target price could be for exiting a long position, or a short-selling target.
#         # We'll assume exiting a long position target and a stop loss for that.
#         df.loc[last_row_index, 'target_price'] = round(last_close * 0.90, 2) # 10% downside target for exiting long
#         df.loc[last_row_index, 'exit_price'] = round(last_close * 1.05, 2)  # 5% stop loss for long if holding
#     # If 'Hold', recommendation prices remain None

#     return df

# # Main function to fetch and process data
# def fetch_and_process_data(symbol, intervals):
#     all_data = []
    
#     # Try to load data from CSV first
#     try:
#         csv_file_name = f"{symbol.replace('.NS','')}signalrecommendationdata.csv" # Updated CSV name
#         if os.path.exists(csv_file_name):
#             # Ensure 'timestamp' is parsed as datetime and other data types are handled
#             df_from_csv = pd.read_csv(csv_file_name, index_col=False, parse_dates=['timestamp'])
#             print(f"✅ Loaded data from CSV: {csv_file_name}")
            
#             # Process timestamps for loaded CSV data
#             if 'timestamp' in df_from_csv.columns:
#                 df_from_csv['timestamp'] = pd.to_datetime(df_from_csv['timestamp'])
#                 # Localize to UTC if naive, then convert to Asia/Kolkata
#                 df_from_csv['timestamp'] = df_from_csv['timestamp'].dt.tz_localize('UTC', errors='coerce').dt.tz_convert(IST) if df_from_csv['timestamp'].dt.tz is None else df_from_csv['timestamp'].dt.tz_convert(IST)
#             else:
#                 print("⚠️ 'timestamp' column not found in CSV after loading. This might indicate an issue with CSV saving/loading.")
            
#             # Apply 15:30:00 timestamp to 1d data loaded from CSV
#             df_1d_csv = df_from_csv[df_from_csv['interval'] == '1d'].copy()
#             if not df_1d_csv.empty:
#                 market_close_time_obj = time(15, 30, 0)
#                 df_1d_csv['timestamp'] = df_1d_csv['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
#                 # Add the new 'candle_time' column for 1d data
#                 df_1d_csv['candle_time'] = df_1d_csv['timestamp'].dt.strftime('%H:%M:%S')
#                 print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for loaded CSV data of {symbol}.")
#                 all_data.append(df_1d_csv)
            
#             # Filter 15m data loaded from CSV to market hours
#             df_15m_csv = df_from_csv[df_from_csv['interval'] == '15m'].copy()
#             if not df_15m_csv.empty:
#                 market_start_time_obj = time(9, 15, 0)
#                 market_close_time_obj = time(15, 30, 0)
#                 df_15m_csv = df_15m_csv[(df_15m_csv['timestamp'].dt.time >= market_start_time_obj) &
#                                          (df_15m_csv['timestamp'].dt.time <= market_close_time_obj)]
#                 if not df_15m_csv.empty:
#                     # Add the new 'candle_time' column for 15m data
#                     df_15m_csv['candle_time'] = df_15m_csv['timestamp'].dt.strftime('%H:%M:%S')
#                     print(f"✅ Loaded and filtered 15m data from CSV for {symbol}")
#                     all_data.append(df_15m_csv)
#                 else:
#                     print(f"⚠️ 15m data from CSV for {symbol} was empty after filtering to market hours.")
#         else:
#             print(f"⚠️ CSV file not found: {csv_file_name}. Fetching fresh data for {symbol}...")
        
#     except Exception as e:
#         print(f"❌ Error loading CSV: {e}. Fetching fresh data for {symbol}...")
#         all_data = [] # Clear all_data to force fresh download

#     # Determine which intervals still need to be fetched
#     fetched_intervals = {df_item['interval'].iloc[0] for df_item in all_data} if all_data else set()

#     for interval in intervals:
#         if interval in fetched_intervals:
#             print(f"Skipping {interval} data fetch as it was loaded from CSV.")
#             continue

#         period = "6mo" if interval == "1d" else "60d" # Period for yfinance download
#         print(f"Fetching {symbol} data for interval {interval}...")
        
#         # Download data from yfinance
#         df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
        
#         if df.empty:
#             print(f"⚠️ No data found for interval: {interval}. Skipping.")
#             continue
        
#         # Standardize column names: convert to lowercase, replace spaces with underscores
#         new_cols = []
#         for col in df.columns:
#             if isinstance(col, tuple):
#                 col_name = col[0].strip().lower().replace(" ", "_")
#             else:
#                 col_name = col.strip().lower().replace(" ", "_")
#             new_cols.append(col_name)
#         df.columns = new_cols

#         if 'close' not in df.columns:
#             print(f"❌ 'close' column not found in downloaded data for {symbol} at interval {interval}. Skipping.")
#             continue

#         # Handle timestamp and timezone conversion
#         if isinstance(df.index, pd.DatetimeIndex):
#             # Localize to UTC if naive, then convert to Asia/Kolkata
#             df['timestamp'] = df.index.tz_localize('UTC').tz_convert(IST) if df.index.tz is None else df.index.tz_convert(IST)
            
#             # Specific handling for 1d data to set timestamp to 15:30:00 IST
#             if interval == '1d':
#                 market_close_time_obj = time(15, 30, 0)
#                 # Create a new datetime object with the date from the original timestamp and the desired time in IST
#                 df['timestamp'] = df['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
#                 print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for {symbol}.")
#             # Filter intraday data to market hours if applicable
#             elif interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
#                 market_start_time_obj = time(9, 15, 0)
#                 market_close_time_obj = time(15, 30, 0)
#                 df = df[(df['timestamp'].dt.time >= market_start_time_obj) &
#                         (df['timestamp'].dt.time <= market_close_time_obj)]
#                 if df.empty:
#                     print(f"⚠️ No intraday data available in market hours (09:15–15:30) for {symbol}. Skipping interval.")
#                     continue
#         else:
#             print(f"❌ Expected datetime index not found for {symbol} at interval {interval}. Skipping.")
#             continue
        
#         # Add the new 'candle_time' column
#         df['candle_time'] = df['timestamp'].dt.strftime('%H:%M:%S')

#         # Fetch stock info (fundamental data)
#         ticker_obj = yf.Ticker(symbol)
#         info = ticker_obj.info # Fetch info once per symbol
        
#         # Calculate indicators and add them to the DataFrame
#         df = calculate_indicators(df, info)
        
#         # Add symbol and interval columns
#         df['symbol'] = symbol
#         df['interval'] = interval

#         # Add the new overall_signal column
#         df['overall_signal'] = generate_overall_signal(df)
        
#         # Calculate and add recommendation prices
#         df = calculate_recommendation_prices(df)

#         # Convert data types for better Supabase compatibility
#         df = df.convert_dtypes()
#         for col in df.columns:
#             if df[col].dtype.name == 'Int64': # Pandas nullable integer type
#                 df[col] = df[col].astype('float64')
        
#         all_data.append(df)
    
#     # Process and save data if any was collected
#     if not all_data:
#         print("❌ No data collected for any interval. Aborting.")
#     else:
#         final_df = pd.concat(all_data)
        
#         # Remove any potential duplicate columns (like '_signal_signal')
#         final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]
        
#         # --- Prepare DataFrame for CSV saving ---
#         # Create a copy to remove timezone info for CSV, while keeping original for Supabase
#         df_for_csv = final_df.copy()
#         # Remove timezone information before saving to CSV for simpler storage
#         # The time is already correctly set to IST 15:30:00 or filtered for intraday
#         df_for_csv['timestamp'] = df_for_csv['timestamp'].dt.tz_localize(None)
#         # Save to CSV, removing the index column
#         df_for_csv.to_csv(f"{symbol.replace('.NS','')}signalrecommendationdata.csv", index=False)
#         print("✅ Combined CSV saved (without index).")
        
#         # --- Upload to Supabase - ACTIVATED ---
#         df_for_supabase = final_df.copy() # Make a copy for Supabase upload
        
#         # The 'df_for_supabase' still has timezone-aware timestamps (IST) which is good for timestamptz
#         upload_to_supabase(df_for_supabase, SUPABASE_TABLE)
#         print("✅ Data uploaded to Supabase.")
        
#         # Print the recommendations for the latest data point of each interval
#         print("\n--- Latest Recommendation Prices ---")
#         for df_item in all_data:
#             if not df_item.empty:
#                 last_row = df_item.iloc[-1]
#                 print(f"Symbol: {last_row['symbol']}, Interval: {last_row['interval']}, Timestamp: {last_row['timestamp']}")
#                 print(f"Overall Signal: {last_row['overall_signal']}")
#                 print(f"Entry Price: {last_row['entry_price']}")
#                 print(f"Exit Price: {last_row['exit_price']}")
#                 print(f"Target Price: {last_row['target_price']}")
#                 print("-" * 30)


# def stock_signal(symbol="ADANIENT.NS", intervals=["1d", "15m"]):
#     return fetch_and_process_data(symbol, intervals)

# # Example usage:
# if __name__ == "__main__":
#     symbol_to_analyze = "ADANIENT.NS"
#     intervals_to_analyze = ["1d", "15m"] 
#     stock_signal(symbol_to_analyze, intervals_to_analyze)











# import yfinance as yf
# import pandas as pd
# import numpy as np
# import ta
# import json
# import requests
# import warnings
# from datetime import datetime, time
# import pytz
# import os 
# import json

# # Suppress warnings
# warnings.filterwarnings("ignore", category=FutureWarning, module="yfinance")
# warnings.filterwarnings("ignore", category=FutureWarning, module="ta.trend")

# # Supabase Configuration - ACTIVATED
# SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
# SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2idonzaphwtmcfvoohIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEh"
# SUPABASE_TABLE = "signals_recommendation"
# SUPABASE_HEADERS = {
#     "apikey": SUPABASE_API_KEY,
#     "Authorization": f"Bearer {SUPABASE_API_KEY}",
#     "Content-Type": "application/json",
#     "Prefer": "return=minimal" # Ensures minimal response for faster uploads
# }

# # Define the Indian Standard Timezone (IST)
# IST = pytz.timezone('Asia/Kolkata')

# # Utility Functions (these remain the same as your provided code)
# def create_signal(series, upper=None, lower=None, method='range', index=None):
#     """
#     Creates a signal (Low/Medium/High or Bullish/Bearish/Neutral) based on a series.
#     Args:
#         series (pd.Series or scalar): The data series to analyze.
#         upper (float, optional): Upper threshold for 'range' method. Not used for 'cross'.
#         lower (float, optional): Lower threshold for 'range' method. Not used for 'cross'.
#         method (str): 'range' for quantile-based signals, 'cross' for zero-cross signals.
#         index (pd.Index, optional): Index to use if series is a scalar.
#     Returns:
#         pd.Series: A series of signal strings.
#     """
#     # If the input is a scalar, convert it to a Series with the given index
#     if np.isscalar(series) or isinstance(series, (int, float, np.number)):
#         if index is None:
#             raise ValueError("Index must be provided for scalar inputs to create_signal")
#         series = pd.Series(series, index=index)
    
#     # Handle cases where the series is all NaN or has too few unique values for qcut
#     if series.isna().all() or series.nunique(dropna=True) <= 1:
#         return pd.Series(["Unknown"] * len(series), index=series.index)

#     if method == 'range':
#         try:
#             # Use qcut for range-based signals (Low, Medium, High)
#             # rank(method='first') helps handle ties for qcut
#             return pd.qcut(series.rank(method='first'), q=3, labels=["Low", "Medium", "High"])
#         except ValueError:
#             # Fallback if qcut fails (e.g., not enough unique values)
#             return pd.Series(["Unknown"] * len(series), index=series.index)
#     elif method == 'cross':
#         # Use np.where for cross-based signals (Bullish, Bearish, Neutral)
#         return np.where(series > 0, "Bullish", np.where(series < 0, "Bearish", "Neutral"))
    
#     # Default to Unknown if method is not recognized
#     return pd.Series(["Unknown"] * len(series), index=series.index)

# def calculate_ev_ebitda(info):
#     """Calculates Enterprise Value to EBITDA ratio from stock info."""
#     try:
#         ev = info.get("enterpriseValue", np.nan)
#         ebitda = info.get("ebitda", np.nan)
#         return ev / ebitda if ev and ebitda else np.nan
#     except:
#         return np.nan

# def calculate_nifty_trend():
#     """Calculates Nifty 50 trend based on 20-day and 50-day moving averages."""
#     nifty = yf.Ticker("^NSEI")
#     hist = nifty.history(period="6mo")
#     if hist.empty:
#         return "Neutral"
#     ma20 = hist['Close'].rolling(20).mean().iloc[-1]
#     ma50 = hist['Close'].rolling(50).mean().iloc[-1]
#     return "Bullish" if ma20 > ma50 else "Bearish" if ma20 < ma50 else "Neutral"

# def calculate_fii_dii_trend():
#     """Calculates FII/DII trend (placeholder values used)."""
#     # In a real application, you would fetch actual FII/DII data.
#     fii_net, dii_net = 1450, -850 # Placeholder values
#     if fii_net > 0 and dii_net > 0: return "Strong Bullish"
#     if fii_net < 0 and dii_net < 0: return "Strong Bearish"
#     if fii_net > 0 and dii_net < 0: return "Bullish"
#     if fii_net < 0 and dii_net > 0: return "Bearish"
#     return "Neutral"

# def upload_to_supabase(df, table_name):
#     """
#     Uploads a pandas DataFrame to a Supabase table in chunks.
#     Args:
#         df (pd.DataFrame): The DataFrame to upload.
#         table_name (str): The name of the Supabase table.
#     """
#     url = f"{SUPABASE_URL}/rest/v1/{table_name}"
#     headers = SUPABASE_HEADERS # Use the global headers defined above

#     # Drop any truly duplicated columns (e.g., if concatenation created them)
#     df = df.loc[:, ~df.columns.duplicated()]

#     # Handle specific column types before upload
#     if 'adj' in df.columns:
#         df = df.drop(columns=['adj']) # Drop 'adj' if it exists (not in schema)
#     if 'volume' in df.columns:
#         try:
#             # Convert volume to integer, handling NaNs
#             df['volume'] = df['volume'].dropna().astype(int)
#         except Exception:
#             print("⚠️ Could not convert volume to int. Keeping as float.")
    
#     # Replace NaN values with None for Supabase compatibility
#     # Also replace inf/-inf with None for JSON compatibility
#     df = df.replace({np.nan: None, np.inf: None, -np.inf: None})

#     def safe_json(obj):
#         """Custom JSON serializer for pandas/numpy types."""
#         if isinstance(obj, (pd.Timestamp, np.datetime64)):
#             # Convert to ISO 8601 string with timezone info for Supabase
#             # This will include the timezone offset if the timestamp is timezone-aware
#             return pd.to_datetime(obj).isoformat()
#         elif isinstance(obj, (np.float64, np.float32, np.float16)):
#             # Handle float and ensure inf/-inf are None (already done by df.replace, but good fallback)
#             if np.isinf(obj) or np.isnan(obj):
#                 return None
#             return float(obj)
#         elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
#             return int(obj)
#         elif isinstance(obj, (np.bool_, bool)):
#             return bool(obj)
#         elif pd.isna(obj) or obj is None:
#             return None
#         # Fallback for other types, ensure it's a string
#         return str(obj)

#     chunk_size = 1000
#     total_rows = len(df)
#     for start in range(0, total_rows, chunk_size):
#         end = start + chunk_size
#         chunk = df.iloc[start:end]
        
#         # Drop rows that are entirely empty after NaN to None conversion
#         chunk = chunk.dropna(how='all')
#         if chunk.empty:
#             print(f"⚠️ Skipping rows {start}–{end}: all rows empty or dropped.")
#             continue

#         data = chunk.to_dict(orient="records")
#         if not data:
#             print(f"⚠️ Skipping rows {start}–{end}: empty JSON records after conversion.")
#             continue

#         print(f"🔄 Uploading rows {start}–{end}")
#         # DEBUG: Print first 2 records of the chunk data
#         if start == 0: 
#             print(f"DEBUG: First 2 records of chunk data for rows {start}-{end}: {data[:2]}")
#         try:
#             json_data = json.dumps(data, default=safe_json)
#             response = requests.post(url, headers=headers, data=json_data)
#             if response.status_code != 201:
#                 print(f"❌ Upload failed for rows {start}–{end}: {response.status_code} – {response.text}")
#             else:
#                 print(f"✅ Uploaded rows {start}–{min(end, total_rows)}")
#         except Exception as e:
#             print(f"❌ Exception during upload of rows {start}–{end}: {str(e)}")

# def calculate_indicators(df, info):
#     """
#     Calculates various technical and fundamental indicators and adds them to the DataFrame.
#     Args:
#         df (pd.DataFrame): The historical stock data (must contain 'open', 'high', 'low', 'close', 'volume').
#         info (dict): Dictionary containing fundamental information from yfinance.
#     Returns:
#         pd.DataFrame: The original DataFrame with added indicator columns.
#     """
#     # Ensure required columns are present for calculations
#     required_cols = ['open', 'high', 'low', 'close', 'adj_close', 'volume']
#     for col in required_cols:
#         if col not in df.columns:
#             raise ValueError(f"Missing required column '{col}' in DataFrame for indicator calculation.")

#     # Dictionary to collect all new indicator series
#     new_indicator_series = {}

#     # Moving Averages
#     new_indicator_series['sma_20'] = ta.trend.sma_indicator(df['close'], 20)
#     new_indicator_series['sma_20_signal'] = create_signal(df['close'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
#     new_indicator_series['ema_20'] = ta.trend.ema_indicator(df['close'], 20)
#     new_indicator_series['ema_20_signal'] = create_signal(new_indicator_series['ema_20'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
#     new_indicator_series['wma_20'] = df['close'].rolling(20).apply(lambda x: np.average(x, weights=range(1, 21)), raw=False)
#     new_indicator_series['wma_20_signal'] = create_signal(df['close'] - new_indicator_series['wma_20'], method='cross', index=df.index)
    
#     # TEMA calculation
#     ema1 = ta.trend.ema_indicator(df['close'], 20)
#     ema2 = ta.trend.ema_indicator(ema1, 20)
#     ema3 = ta.trend.ema_indicator(ema2, 20)
#     new_indicator_series['tema_20'] = (3 * ema1) - (3 * ema2) + ema3
#     new_indicator_series['tema_20_signal'] = create_signal(df['close'] - new_indicator_series['tema_20'], method='cross', index=df.index)

#     # Momentum Indicators
#     new_indicator_series['macd'] = ta.trend.macd_diff(df['close'])
#     new_indicator_series['macd_signal'] = create_signal(new_indicator_series['macd'], method='cross', index=df.index)
    
#     new_indicator_series['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
#     new_indicator_series['adx_signal'] = create_signal(new_indicator_series['adx'], 25, 20, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
#     new_indicator_series['sar_signal'] = create_signal(df['close'] - new_indicator_series['sar'], method='cross', index=df.index)
    
#     ich = ta.trend.IchimokuIndicator(df['high'], df['low'])
#     new_indicator_series['ichimoku_base_line'] = ich.ichimoku_base_line()
#     new_indicator_series['ichimoku_base_line_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_base_line'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_conversion'] = ich.ichimoku_conversion_line()
#     new_indicator_series['ichimoku_conversion_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_conversion'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_a'] = ich.ichimoku_a()
#     new_indicator_series['ichimoku_a_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_a'], method='cross', index=df.index)
#     new_indicator_series['ichimoku_b'] = ich.ichimoku_b()
#     new_indicator_series['ichimoku_b_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_b'], method='cross', index=df.index)
    
#     new_indicator_series['rsi'] = ta.momentum.rsi(df['close'], 14)
#     new_indicator_series['rsi_signal'] = create_signal(new_indicator_series['rsi'], 70, 30, method='range', index=df.index) # Explicitly 'range'
    
#     stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
#     new_indicator_series['stoch_k'] = stoch.stoch()
#     new_indicator_series['stoch_k_signal'] = create_signal(new_indicator_series['stoch_k'], 80, 20, method='range', index=df.index) # Explicitly 'range'
#     new_indicator_series['stoch_d'] = stoch.stoch_signal()
#     new_indicator_series['stoch_d_signal'] = create_signal(new_indicator_series['stoch_d'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
#     new_indicator_series['willr_signal'] = create_signal(new_indicator_series['willr'], -20, -80, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['roc'] = ta.momentum.roc(df['close'], 12)
#     new_indicator_series['roc_signal'] = create_signal(new_indicator_series['roc'], method='cross', index=df.index)

#     # Volume Indicators
#     new_indicator_series['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['mfi_signal'] = create_signal(new_indicator_series['mfi'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
#     bb = ta.volatility.BollingerBands(df['close'])
#     new_indicator_series['bb_bbm'] = bb.bollinger_mavg()
#     new_indicator_series['bb_bbm_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbm'], method='cross', index=df.index)
#     new_indicator_series['bb_bbh'] = bb.bollinger_hband()
#     new_indicator_series['bb_bbh_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbh'], method='cross', index=df.index)
#     new_indicator_series['bb_bbl'] = bb.bollinger_lband()
#     new_indicator_series['bb_bbl_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbl'], method='cross', index=df.index)
    
#     new_indicator_series['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
#     new_indicator_series['atr_signal'] = create_signal(new_indicator_series['atr'], method='range', index=df.index)
    
#     new_indicator_series['stddev'] = df['close'].rolling(20).std()
#     new_indicator_series['stddev_signal'] = create_signal(new_indicator_series['stddev'], method='range', index=df.index)
    
#     new_indicator_series['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
#     new_indicator_series['obv_signal'] = create_signal(new_indicator_series['obv'].diff(), method='cross', index=df.index)
    
#     tp = (df['high'] + df['low'] + df['close']) / 3
#     new_indicator_series['vwap'] = (tp * df['volume']).cumsum() / df['volume'].cumsum()
#     new_indicator_series['vwap_signal'] = create_signal(df['close'] - new_indicator_series['vwap'], method='cross', index=df.index)
    
#     new_indicator_series['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['cmf_signal'] = create_signal(new_indicator_series['cmf'], method='range', index=df.index)
    
#     new_indicator_series['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
#     new_indicator_series['adl_signal'] = create_signal(new_indicator_series['adl'].diff(), method='cross', index=df.index)

#     # Other Technical Indicators
#     new_indicator_series['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
#     new_indicator_series['cci_signal'] = create_signal(new_indicator_series['cci'], 100, -100, method='range', index=df.index) # Explicitly 'range'
    
#     new_indicator_series['pivot'] = (df['high'] + df['low'] + df['close']) / 3
#     new_indicator_series['pivot_signal'] = create_signal(df['close'] - new_indicator_series['pivot'], method='cross', index=df.index)
    
#     new_indicator_series['pp_r1'] = 2 * new_indicator_series['pivot'] - df['low']
#     new_indicator_series['pp_r1_signal'] = create_signal(df['close'] - new_indicator_series['pp_r1'], method='cross', index=df.index)
#     new_indicator_series['pp_s1'] = 2 * new_indicator_series['pivot'] - df['high']
#     new_indicator_series['pp_s1_signal'] = create_signal(df['close'] - new_indicator_series['pp_s1'], method='cross', index=df.index)
#     new_indicator_series['pp_r2'] = new_indicator_series['pivot'] + (df['high'] - df['low'])
#     new_indicator_series['pp_r2_signal'] = create_signal(df['close'] - new_indicator_series['pp_r2'], method='cross', index=df.index)
#     new_indicator_series['pp_s2'] = new_indicator_series['pivot'] - (df['high'] - df['low'])
#     new_indicator_series['pp_s2_signal'] = create_signal(df['close'] - new_indicator_series['pp_s2'], method='cross', index=df.index)

#     # Fundamental Indicators (using info dictionary)
#     new_indicator_series['p_e_ratio'] = df['close'] / info.get("trailingEps", np.nan)
#     new_indicator_series['p_e_ratio_signal'] = create_signal(new_indicator_series['p_e_ratio'], method='range', index=df.index)
    
#     new_indicator_series['eps'] = pd.Series(info.get("trailingEps", np.nan), index=df.index)
#     new_indicator_series['eps_signal'] = create_signal(new_indicator_series['eps'], method='range', index=df.index)
    
#     new_indicator_series['p_b_ratio'] = df['close'] / info.get("bookValue", np.nan)
#     new_indicator_series['p_b_ratio_signal'] = create_signal(new_indicator_series['p_b_ratio'], method='range', index=df.index)
    
#     new_indicator_series['dividend_yield'] = pd.Series(info.get("dividendYield", 0) * 100, index=df.index)
#     new_indicator_series['dividend_yield_signal'] = create_signal(new_indicator_series['dividend_yield'], method='range', index=df.index)
    
#     new_indicator_series['roe'] = pd.Series(info.get("returnOnEquity", np.nan), index=df.index)
#     new_indicator_series['roe_signal'] = create_signal(new_indicator_series['roe'], method='range', index=df.index)
    
#     new_indicator_series['roce'] = pd.Series(info.get("returnOnCapitalEmployed", np.nan), index=df.index)
#     new_indicator_series['roce_signal'] = create_signal(new_indicator_series['roce'], method='range', index=df.index)
    
#     new_indicator_series['revenue_growth'] = pd.Series(info.get("revenueGrowth", np.nan) * 100, index=df.index)
#     new_indicator_series['revenue_growth_signal'] = create_signal(new_indicator_series['revenue_growth'], method='range', index=df.index)
    
#     new_indicator_series['net_profit_margin'] = pd.Series(info.get("netMargins", np.nan) * 100, index=df.index)
#     new_indicator_series['net_profit_margin_signal'] = create_signal(new_indicator_series['net_profit_margin'], method='range', index=df.index)
    
#     new_indicator_series['de_ratio'] = pd.Series(info.get("debtToEquity", np.nan), index=df.index)
#     new_indicator_series['de_ratio_signal'] = create_signal(new_indicator_series['de_ratio'], method='range', index=df.index)
    
#     new_indicator_series['current_ratio'] = pd.Series(info.get("currentRatio", np.nan), index=df.index)
#     new_indicator_series['current_ratio_signal'] = create_signal(new_indicator_series['current_ratio'], method='range', index=df.index)
    
#     new_indicator_series['interest_coverage_ratio'] = pd.Series(info.get("ebitdaMargins", np.nan), index=df.index)
#     new_indicator_series['interest_coverage_ratio_signal'] = create_signal(new_indicator_series['interest_coverage_ratio'], method='range', index=df.index)
    
#     new_indicator_series['ev_ebitda'] = pd.Series(calculate_ev_ebitda(info), index=df.index)
#     new_indicator_series['ev_ebitda_signal'] = create_signal(new_indicator_series['ev_ebitda'], method='range', index=df.index)

#     # Macro & Sentiment Indicators (placeholders in info)
#     new_indicator_series['nifty_trend'] = pd.Series(calculate_nifty_trend(), index=df.index)
#     new_indicator_series['nifty_trend_signal'] = new_indicator_series['nifty_trend'] # This is a direct copy of categorical trend
    
#     new_indicator_series['fii_dii_trend'] = pd.Series(calculate_fii_dii_trend(), index=df.index)
#     new_indicator_series['fii_dii_trend_signal'] = new_indicator_series['fii_dii_trend'] # Direct copy

#     # Additional placeholder columns from info
#     for col in ['sectoral_index_trend', 'gdp_growth', 'cpi_inflation', 'rbi_repo_rate',
#                 'corp_earnings', 'put_call_ratio', 'india_vix', 'open_interest',
#                 'advance_decline_ratio', 'social_sentiment', 'retail_vs_institutional',
#                 'arima_signal', 'lstm_signal', 'rf_gb_prediction', 'cluster_signal',
#                 'rl_position_sizing']:
#         val = info.get(col, np.nan)
#         # Create a Series from the scalar value, ensuring it has the correct index
#         series_val = pd.Series(val, index=df.index)
#         new_indicator_series[col] = series_val
        
#         # Only create signal if the series is not all NaN and has unique values
#         if not pd.isna(series_val).all() and series_val.nunique(dropna=True) > 1:
#             new_indicator_series[f"{col}_signal"] = create_signal(series_val, method='range', index=df.index)
#         else:
#             new_indicator_series[f"{col}_signal"] = pd.Series(["Unknown"] * len(df), index=df.index)

#     # Create the indicators_df from the collected series in one go
#     indicators_df = pd.DataFrame(new_indicator_series)
    
#     # Concatenate the original DataFrame with the newly calculated indicators
#     # This ensures no duplication of original columns like 'close'
#     df = pd.concat([df, indicators_df], axis=1)
#     return df

# def generate_overall_signal(df):
#     """
#     Generates an overall Buy/Sell/Hold signal based on the analysis of all other signals.
#     Args:
#         df (pd.DataFrame): DataFrame containing all stock data and signals.
#     Returns:
#         pd.Series: A Series with 'Buy', 'Sell', or 'Hold' for each row.
#     """
#     # Define signal columns to consider for overall signal generation
#     signal_columns = [col for col in df.columns if col.endswith('_signal') and col != 'overall_signal']
#     overall_signals = []
#     for index, row in df.iterrows():
#         score = 0
#         for signal_col in signal_columns:
#             value = row.get(signal_col, 'Unknown')
#             if value in ['Bullish', 'High', 'Strong Bullish']:
#                 score += 1
#             elif value in ['Bearish', 'Low', 'Strong Bearish']:
#                 score -= 1
        
#         # Determine overall signal based on score
#         if score > 5: # Threshold for "Buy"
#             overall_signals.append("Buy")
#         elif score < -5: # Threshold for "Sell"
#             overall_signals.append("Sell")
#         else:
#             overall_signals.append("Hold")
    
#     return pd.Series(overall_signals, index=df.index)

# def calculate_recommendation_prices(df):
#     """
#     Calculates entry, exit, and target prices based on the overall_signal for each data point.
#     Args:
#         df (pd.DataFrame): DataFrame containing stock data and overall_signal.
#     Returns:
#         pd.DataFrame: Original DataFrame with 'entry_price', 'exit_price', 'target_price' columns added.
#     """
#     # Initialize new columns with None
#     df['entry_price'] = None
#     df['exit_price'] = None
#     df['target_price'] = None

#     if df.empty:
#         return df

#     # Iterate through each row to calculate recommendation prices
#     for index, row in df.iterrows():
#         current_close = row['close']
#         overall_signal = row['overall_signal']

#         if overall_signal == 'Buy':
#             df.loc[index, 'entry_price'] = round(current_close, 2)
#             df.loc[index, 'target_price'] = round(current_close * 1.10, 2)  # 10% upside target
#             df.loc[index, 'exit_price'] = round(current_close * 0.95, 2)   # 5% stop loss
#         elif overall_signal == 'Sell':
#             # For a 'Sell' signal, target price could be for exiting a long position, or a short-selling target.
#             # We'll assume exiting a long position target and a stop loss for that.
#             df.loc[index, 'target_price'] = round(current_close * 0.90, 2) # 10% downside target for exiting long
#             df.loc[index, 'exit_price'] = round(current_close * 1.05, 2)  # 5% stop loss for long if holding
#         # If 'Hold', recommendation prices remain None by default

#     return df

# # Main function to fetch and process data
# def fetch_and_process_data(symbol, intervals):
#     all_data = []
    
#     # Try to load data from CSV first
#     try:
#         csv_file_name = f"{symbol.replace('.NS','')}signalrecommendationdata.csv" # Updated CSV name
#         if os.path.exists(csv_file_name):
#             # Ensure 'timestamp' is parsed as datetime and other data types are handled
#             df_from_csv = pd.read_csv(csv_file_name, index_col=False, parse_dates=['timestamp'])
#             print(f"✅ Loaded data from CSV: {csv_file_name}")
            
#             # Process timestamps for loaded CSV data
#             if 'timestamp' in df_from_csv.columns:
#                 df_from_csv['timestamp'] = pd.to_datetime(df_from_csv['timestamp'])
#                 # Localize to UTC if naive, then convert to Asia/Kolkata
#                 df_from_csv['timestamp'] = df_from_csv['timestamp'].dt.tz_localize('UTC', errors='coerce').dt.tz_convert(IST) if df_from_csv['timestamp'].dt.tz is None else df_from_csv['timestamp'].dt.tz_convert(IST)
#             else:
#                 print("⚠️ 'timestamp' column not found in CSV after loading. This might indicate an issue with CSV saving/loading.")
            
#             # Apply 15:30:00 timestamp to 1d data loaded from CSV
#             df_1d_csv = df_from_csv[df_from_csv['interval'] == '1d'].copy()
#             if not df_1d_csv.empty:
#                 market_close_time_obj = time(15, 30, 0)
#                 df_1d_csv['timestamp'] = df_1d_csv['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
#                 # Add the new 'candle_time' column for 1d data
#                 df_1d_csv['candle_time'] = df_1d_csv['timestamp'].dt.strftime('%H:%M:%S')
#                 print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for loaded CSV data of {symbol}.")
#                 all_data.append(df_1d_csv)
            
#             # Filter 15m data loaded from CSV to market hours
#             df_15m_csv = df_from_csv[df_from_csv['interval'] == '15m'].copy()
#             if not df_15m_csv.empty:
#                 market_start_time_obj = time(9, 15, 0)
#                 market_close_time_obj = time(15, 30, 0)
#                 df_15m_csv = df_15m_csv[(df_15m_csv['timestamp'].dt.time >= market_start_time_obj) &
#                                          (df_15m_csv['timestamp'].dt.time <= market_close_time_obj)]
#                 if not df_15m_csv.empty:
#                     # Add the new 'candle_time' column for 15m data
#                     df_15m_csv['candle_time'] = df_15m_csv['timestamp'].dt.strftime('%H:%M:%S')
#                     print(f"✅ Loaded and filtered 15m data from CSV for {symbol}")
#                     all_data.append(df_15m_csv)
#                 else:
#                     print(f"⚠️ 15m data from CSV for {symbol} was empty after filtering to market hours.")
#         else:
#             print(f"⚠️ CSV file not found: {csv_file_name}. Fetching fresh data for {symbol}...")
        
#     except Exception as e:
#         print(f"❌ Error loading CSV: {e}. Fetching fresh data for {symbol}...")
#         all_data = [] # Clear all_data to force fresh download

#     # Determine which intervals still need to be fetched
#     fetched_intervals = {df_item['interval'].iloc[0] for df_item in all_data} if all_data else set()

#     for interval in intervals:
#         if interval in fetched_intervals:
#             print(f"Skipping {interval} data fetch as it was loaded from CSV.")
#             continue

#         period = "6mo" if interval == "1d" else "60d" # Period for yfinance download
#         print(f"Fetching {symbol} data for interval {interval}...")
        
#         # Download data from yfinance
#         df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
        
#         if df.empty:
#             print(f"⚠️ No data found for interval: {interval}. Skipping.")
#             continue
        
#         # Standardize column names: convert to lowercase, replace spaces with underscores
#         new_cols = []
#         for col in df.columns:
#             if isinstance(col, tuple):
#                 col_name = col[0].strip().lower().replace(" ", "_")
#             else:
#                 col_name = col.strip().lower().replace(" ", "_")
#             new_cols.append(col_name)
#         df.columns = new_cols

#         if 'close' not in df.columns:
#             print(f"❌ 'close' column not found in downloaded data for {symbol} at interval {interval}. Skipping.")
#             continue

#         # Handle timestamp and timezone conversion
#         if isinstance(df.index, pd.DatetimeIndex):
#             # Localize to UTC if naive, then convert to Asia/Kolkata
#             df['timestamp'] = df.index.tz_localize('UTC').tz_convert(IST) if df.index.tz is None else df.index.tz_convert(IST)
            
#             # Specific handling for 1d data to set timestamp to 15:30:00 IST
#             if interval == '1d':
#                 market_close_time_obj = time(15, 30, 0)
#                 # Create a new datetime object with the date from the original timestamp and the desired time in IST
#                 df['timestamp'] = df['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
#                 print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for {symbol}.")
#             # Filter intraday data to market hours if applicable
#             elif interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
#                 market_start_time_obj = time(9, 15, 0)
#                 market_close_time_obj = time(15, 30, 0)
#                 df = df[(df['timestamp'].dt.time >= market_start_time_obj) &
#                         (df['timestamp'].dt.time <= market_close_time_obj)]
#                 if df.empty:
#                     print(f"⚠️ No intraday data available in market hours (09:15–15:30) for {symbol}. Skipping interval.")
#                     continue
#         else:
#             print(f"❌ Expected datetime index not found for {symbol} at interval {interval}. Skipping.")
#             continue
        
#         # Add the new 'candle_time' column
#         df['candle_time'] = df['timestamp'].dt.strftime('%H:%M:%S')

#         # Fetch stock info (fundamental data)
#         ticker_obj = yf.Ticker(symbol)
#         info = ticker_obj.info # Fetch info once per symbol
        
#         # Calculate indicators and add them to the DataFrame
#         df = calculate_indicators(df, info)
        
#         # Add symbol and interval columns
#         df['symbol'] = symbol
#         df['interval'] = interval

#         # Add the new overall_signal column
#         df['overall_signal'] = generate_overall_signal(df)
        
#         # Calculate and add recommendation prices for ALL rows
#         df = calculate_recommendation_prices(df)

#         # Convert data types for better Supabase compatibility
#         df = df.convert_dtypes()
#         for col in df.columns:
#             if df[col].dtype.name == 'Int64': # Pandas nullable integer type
#                 df[col] = df[col].astype('float64')
        
#         all_data.append(df)
    
#     # Process and save data if any was collected
#     if not all_data:
#         print("❌ No data collected for any interval. Aborting.")
#     else:
#         final_df = pd.concat(all_data)
        
#         # Remove any potential duplicate columns (like '_signal_signal')
#         final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]
        
#         # --- Prepare DataFrame for CSV saving ---
#         # Create a copy to remove timezone info for CSV, while keeping original for Supabase
#         df_for_csv = final_df.copy()
#         # Remove timezone information before saving to CSV for simpler storage
#         # The time is already correctly set to IST 15:30:00 or filtered for intraday
#         df_for_csv['timestamp'] = df_for_csv['timestamp'].dt.tz_localize(None)
#         # Save to CSV, removing the index column
#         df_for_csv.to_csv(f"{symbol.replace('.NS','')}signalrecommendationdata.csv", index=False)
#         print("✅ Combined CSV saved (without index).")
        
#         # --- Upload to Supabase - ACTIVATED ---
#         df_for_supabase = final_df.copy() # Make a copy for Supabase upload
        
#         # The 'df_for_supabase' still has timezone-aware timestamps (IST) which is good for timestamptz
#         upload_to_supabase(df_for_supabase, SUPABASE_TABLE)
#         print("✅ Data uploaded to Supabase.")
        
#         # Print the recommendations for the latest data point of each interval
#         print("\n--- Latest Recommendation Prices ---")
#         for df_item in all_data:
#             if not df_item.empty:
#                 last_row = df_item.iloc[-1]
#                 print(f"Symbol: {last_row['symbol']}, Interval: {last_row['interval']}, Timestamp: {last_row['timestamp']}")
#                 print(f"Overall Signal: {last_row['overall_signal']}")
#                 print(f"Entry Price: {last_row['entry_price']}")
#                 print(f"Exit Price: {last_row['exit_price']}")
#                 print(f"Target Price: {last_row['target_price']}")
#                 print("-" * 30)


# def stock_signal(symbol="ADANIENT.NS", intervals=["1d", "15m"]):
#     return fetch_and_process_data(symbol, intervals)

# # Example usage:
# if __name__ == "__main__":
#     symbol_to_analyze = "ADANIENT.NS"
#     intervals_to_analyze = ["1d", "15m"] 
#     stock_signal(symbol_to_analyze, intervals_to_analyze)










import yfinance as yf
import pandas as pd
import numpy as np
import ta
import json
import requests
import warnings
from datetime import datetime, time
import pytz
import os 
import json

# Suppress warnings
warnings.filterwarnings("ignore", category=FutureWarning, module="yfinance")
warnings.filterwarnings("ignore", category=FutureWarning, module="ta.trend")

# Supabase Configuration - ACTIVATED
SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2idonzaphwtmcfvoohIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEh"
SUPABASE_TABLE = "signals_recommendation"
SUPABASE_HEADERS = {
    "apikey": SUPABASE_API_KEY,
    "Authorization": f"Bearer {SUPABASE_API_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=minimal" # Ensures minimal response for faster uploads
}

# Define the Indian Standard Timezone (IST)
IST = pytz.timezone('Asia/Kolkata')

# Utility Functions (these remain the same as your provided code)
def create_signal(series, upper=None, lower=None, method='range', index=None):
    """
    Creates a signal (Low/Medium/High or Bullish/Bearish/Neutral) based on a series.
    Args:
        series (pd.Series or scalar): The data series to analyze.
        upper (float, optional): Upper threshold for 'range' method. Not used for 'cross'.
        lower (float, optional): Lower threshold for 'range' method. Not used for 'cross'.
        method (str): 'range' for quantile-based signals, 'cross' for zero-cross signals.
        index (pd.Index, optional): Index to use if series is a scalar.
    Returns:
        pd.Series: A series of signal strings.
    """
    # If the input is a scalar, convert it to a Series with the given index
    if np.isscalar(series) or isinstance(series, (int, float, np.number)):
        if index is None:
            raise ValueError("Index must be provided for scalar inputs to create_signal")
        series = pd.Series(series, index=index)
    
    # Handle cases where the series is all NaN or has too few unique values for qcut
    if series.isna().all() or series.nunique(dropna=True) <= 1:
        return pd.Series(["Unknown"] * len(series), index=series.index)

    if method == 'range':
        try:
            # Use qcut for range-based signals (Low, Medium, High)
            # rank(method='first') helps handle ties for qcut
            return pd.qcut(series.rank(method='first'), q=3, labels=["Low", "Medium", "High"])
        except ValueError:
            # Fallback if qcut fails (e.g., not enough unique values)
            return pd.Series(["Unknown"] * len(series), index=series.index)
    elif method == 'cross':
        # Use np.where for cross-based signals (Bullish, Bearish, Neutral)
        return np.where(series > 0, "Bullish", np.where(series < 0, "Bearish", "Neutral"))
    
    # Default to Unknown if method is not recognized
    return pd.Series(["Unknown"] * len(series), index=series.index)

def calculate_ev_ebitda(info):
    """Calculates Enterprise Value to EBITDA ratio from stock info."""
    try:
        ev = info.get("enterpriseValue", np.nan)
        ebitda = info.get("ebitda", np.nan)
        return ev / ebitda if ev and ebitda else np.nan
    except:
        return np.nan

def calculate_nifty_trend():
    """Calculates Nifty 50 trend based on 20-day and 50-day moving averages."""
    nifty = yf.Ticker("^NSEI")
    hist = nifty.history(period="6mo")
    if hist.empty:
        return "Neutral"
    ma20 = hist['Close'].rolling(20).mean().iloc[-1]
    ma50 = hist['Close'].rolling(50).mean().iloc[-1]
    return "Bullish" if ma20 > ma50 else "Bearish" if ma20 < ma50 else "Neutral"

def calculate_fii_dii_trend():
    """Calculates FII/DII trend (placeholder values used)."""
    # In a real application, you would fetch actual FII/DII data.
    fii_net, dii_net = 1450, -850 # Placeholder values
    if fii_net > 0 and dii_net > 0: return "Strong Bullish"
    if fii_net < 0 and dii_net < 0: return "Strong Bearish"
    if fii_net > 0 and dii_net < 0: return "Bullish"
    if fii_net < 0 and dii_net > 0: return "Bearish"
    return "Neutral"

def upload_to_supabase(df, table_name):
    """
    Uploads a pandas DataFrame to a Supabase table in chunks.
    Args:
        df (pd.DataFrame): The DataFrame to upload.
        table_name (str): The name of the Supabase table.
    """
    url = f"{SUPABASE_URL}/rest/v1/{table_name}"
    headers = SUPABASE_HEADERS # Use the global headers defined above

    # Drop any truly duplicated columns (e.g., if concatenation created them)
    df = df.loc[:, ~df.columns.duplicated()]

    # Handle specific column types before upload
    if 'adj' in df.columns:
        df = df.drop(columns=['adj']) # Drop 'adj' if it exists (not in schema)
    if 'volume' in df.columns:
        try:
            # Convert volume to integer, handling NaNs
            df['volume'] = df['volume'].dropna().astype(int)
        except Exception:
            print("⚠️ Could not convert volume to int. Keeping as float.")
    
    # Replace NaN values with None for Supabase compatibility
    # Also replace inf/-inf with None for JSON compatibility
    df = df.replace({np.nan: None, np.inf: None, -np.inf: None})

    def safe_json(obj):
        """Custom JSON serializer for pandas/numpy types."""
        if isinstance(obj, (pd.Timestamp, np.datetime64)):
            # Convert to ISO 8601 string with timezone info for Supabase
            # This will include the timezone offset if the timestamp is timezone-aware
            return pd.to_datetime(obj).isoformat()
        elif isinstance(obj, (np.float64, np.float32, np.float16)):
            # Handle float and ensure inf/-inf are None (already done by df.replace, but good fallback)
            if np.isinf(obj) or np.isnan(obj):
                return None
            return float(obj)
        elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        elif isinstance(obj, (np.bool_, bool)):
            return bool(obj)
        elif pd.isna(obj) or obj is None:
            return None
        # Fallback for other types, ensure it's a string
        return str(obj)

    chunk_size = 1000
    total_rows = len(df)
    for start in range(0, total_rows, chunk_size):
        end = start + chunk_size
        chunk = df.iloc[start:end]
        
        # Drop rows that are entirely empty after NaN to None conversion
        chunk = chunk.dropna(how='all')
        if chunk.empty:
            print(f"⚠️ Skipping rows {start}–{end}: all rows empty or dropped.")
            continue

        data = chunk.to_dict(orient="records")
        if not data:
            print(f"⚠️ Skipping rows {start}–{end}: empty JSON records after conversion.")
            continue

        print(f"🔄 Uploading rows {start}–{end}")
        # DEBUG: Print first 2 records of the chunk data
        if start == 0: 
            print(f"DEBUG: First 2 records of chunk data for rows {start}-{end}: {data[:2]}")
        try:
            json_data = json.dumps(data, default=safe_json)
            response = requests.post(url, headers=headers, data=json_data)
            if response.status_code != 201:
                print(f"❌ Upload failed for rows {start}–{end}: {response.status_code} – {response.text}")
            else:
                print(f"✅ Uploaded rows {start}–{min(end, total_rows)}")
        except Exception as e:
            print(f"❌ Exception during upload of rows {start}–{end}: {str(e)}")

def calculate_indicators(df, info):
    """
    Calculates various technical and fundamental indicators and adds them to the DataFrame.
    Args:
        df (pd.DataFrame): The historical stock data (must contain 'open', 'high', 'low', 'close', 'volume').
        info (dict): Dictionary containing fundamental information from yfinance.
    Returns:
        pd.DataFrame: The original DataFrame with added indicator columns.
    """
    # Ensure required columns are present for calculations
    required_cols = ['open', 'high', 'low', 'close', 'adj_close', 'volume']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column '{col}' in DataFrame for indicator calculation.")

    # Dictionary to collect all new indicator series
    new_indicator_series = {}

    # Moving Averages
    new_indicator_series['sma_20'] = ta.trend.sma_indicator(df['close'], 20)
    new_indicator_series['sma_20_signal'] = create_signal(df['close'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
    new_indicator_series['ema_20'] = ta.trend.ema_indicator(df['close'], 20)
    new_indicator_series['ema_20_signal'] = create_signal(new_indicator_series['ema_20'] - new_indicator_series['sma_20'], method='cross', index=df.index)
    
    new_indicator_series['wma_20'] = df['close'].rolling(20).apply(lambda x: np.average(x, weights=range(1, 21)), raw=False)
    new_indicator_series['wma_20_signal'] = create_signal(df['close'] - new_indicator_series['wma_20'], method='cross', index=df.index)
    
    # TEMA calculation
    ema1 = ta.trend.ema_indicator(df['close'], 20)
    ema2 = ta.trend.ema_indicator(ema1, 20)
    ema3 = ta.trend.ema_indicator(ema2, 20)
    new_indicator_series['tema_20'] = (3 * ema1) - (3 * ema2) + ema3
    new_indicator_series['tema_20_signal'] = create_signal(df['close'] - new_indicator_series['tema_20'], method='cross', index=df.index)

    # Momentum Indicators
    new_indicator_series['macd'] = ta.trend.macd_diff(df['close'])
    new_indicator_series['macd_signal'] = create_signal(new_indicator_series['macd'], method='cross', index=df.index)
    
    new_indicator_series['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
    new_indicator_series['adx_signal'] = create_signal(new_indicator_series['adx'], 25, 20, method='range', index=df.index) # Explicitly 'range'
    
    new_indicator_series['sar'] = ta.trend.psar_up(df['high'], df['low'], df['close'])
    new_indicator_series['sar_signal'] = create_signal(df['close'] - new_indicator_series['sar'], method='cross', index=df.index)
    
    ich = ta.trend.IchimokuIndicator(df['high'], df['low'])
    new_indicator_series['ichimoku_base_line'] = ich.ichimoku_base_line()
    new_indicator_series['ichimoku_base_line_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_base_line'], method='cross', index=df.index)
    new_indicator_series['ichimoku_conversion'] = ich.ichimoku_conversion_line()
    new_indicator_series['ichimoku_conversion_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_conversion'], method='cross', index=df.index)
    new_indicator_series['ichimoku_a'] = ich.ichimoku_a()
    new_indicator_series['ichimoku_a_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_a'], method='cross', index=df.index)
    new_indicator_series['ichimoku_b'] = ich.ichimoku_b()
    new_indicator_series['ichimoku_b_signal'] = create_signal(df['close'] - new_indicator_series['ichimoku_b'], method='cross', index=df.index)
    
    new_indicator_series['rsi'] = ta.momentum.rsi(df['close'], 14)
    new_indicator_series['rsi_signal'] = create_signal(new_indicator_series['rsi'], 70, 30, method='range', index=df.index) # Explicitly 'range'
    
    stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
    new_indicator_series['stoch_k'] = stoch.stoch()
    new_indicator_series['stoch_k_signal'] = create_signal(new_indicator_series['stoch_k'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    new_indicator_series['stoch_d'] = stoch.stoch_signal()
    new_indicator_series['stoch_d_signal'] = create_signal(new_indicator_series['stoch_d'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
    new_indicator_series['willr'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
    new_indicator_series['willr_signal'] = create_signal(new_indicator_series['willr'], -20, -80, method='range', index=df.index) # Explicitly 'range'
    
    new_indicator_series['roc'] = ta.momentum.roc(df['close'], 12)
    new_indicator_series['roc_signal'] = create_signal(new_indicator_series['roc'], method='cross', index=df.index)

    # Volume Indicators
    new_indicator_series['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
    new_indicator_series['mfi_signal'] = create_signal(new_indicator_series['mfi'], 80, 20, method='range', index=df.index) # Explicitly 'range'
    
    bb = ta.volatility.BollingerBands(df['close'])
    new_indicator_series['bb_bbm'] = bb.bollinger_mavg()
    new_indicator_series['bb_bbm_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbm'], method='cross', index=df.index)
    new_indicator_series['bb_bbh'] = bb.bollinger_hband()
    new_indicator_series['bb_bbh_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbh'], method='cross', index=df.index)
    new_indicator_series['bb_bbl'] = bb.bollinger_lband()
    new_indicator_series['bb_bbl_signal'] = create_signal(df['close'] - new_indicator_series['bb_bbl'], method='cross', index=df.index)
    
    new_indicator_series['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
    new_indicator_series['atr_signal'] = create_signal(new_indicator_series['atr'], method='range', index=df.index)
    
    new_indicator_series['stddev'] = df['close'].rolling(20).std()
    new_indicator_series['stddev_signal'] = create_signal(new_indicator_series['stddev'], method='range', index=df.index)
    
    new_indicator_series['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
    new_indicator_series['obv_signal'] = create_signal(new_indicator_series['obv'].diff(), method='cross', index=df.index)
    
    tp = (df['high'] + df['low'] + df['close']) / 3
    new_indicator_series['vwap'] = (tp * df['volume']).cumsum() / df['volume'].cumsum()
    new_indicator_series['vwap_signal'] = create_signal(df['close'] - new_indicator_series['vwap'], method='cross', index=df.index)
    
    new_indicator_series['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
    new_indicator_series['cmf_signal'] = create_signal(new_indicator_series['cmf'], method='range', index=df.index)
    
    new_indicator_series['adl'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
    new_indicator_series['adl_signal'] = create_signal(new_indicator_series['adl'].diff(), method='cross', index=df.index)

    # Other Technical Indicators
    new_indicator_series['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
    new_indicator_series['cci_signal'] = create_signal(new_indicator_series['cci'], 100, -100, method='range', index=df.index) # Explicitly 'range'
    
    new_indicator_series['pivot'] = (df['high'] + df['low'] + df['close']) / 3
    new_indicator_series['pivot_signal'] = create_signal(df['close'] - new_indicator_series['pivot'], method='cross', index=df.index)
    
    new_indicator_series['pp_r1'] = 2 * new_indicator_series['pivot'] - df['low']
    new_indicator_series['pp_r1_signal'] = create_signal(df['close'] - new_indicator_series['pp_r1'], method='cross', index=df.index)
    new_indicator_series['pp_s1'] = 2 * new_indicator_series['pivot'] - df['high']
    new_indicator_series['pp_s1_signal'] = create_signal(df['close'] - new_indicator_series['pp_s1'], method='cross', index=df.index)
    new_indicator_series['pp_r2'] = new_indicator_series['pivot'] + (df['high'] - df['low'])
    new_indicator_series['pp_r2_signal'] = create_signal(df['close'] - new_indicator_series['pp_r2'], method='cross', index=df.index)
    new_indicator_series['pp_s2'] = new_indicator_series['pivot'] - (df['high'] - df['low'])
    new_indicator_series['pp_s2_signal'] = create_signal(df['close'] - new_indicator_series['pp_s2'], method='cross', index=df.index)

    # Fundamental Indicators (using info dictionary)
    new_indicator_series['p_e_ratio'] = df['close'] / info.get("trailingEps", np.nan)
    new_indicator_series['p_e_ratio_signal'] = create_signal(new_indicator_series['p_e_ratio'], method='range', index=df.index)
    
    new_indicator_series['eps'] = pd.Series(info.get("trailingEps", np.nan), index=df.index)
    new_indicator_series['eps_signal'] = create_signal(new_indicator_series['eps'], method='range', index=df.index)
    
    new_indicator_series['p_b_ratio'] = df['close'] / info.get("bookValue", np.nan)
    new_indicator_series['p_b_ratio_signal'] = create_signal(new_indicator_series['p_b_ratio'], method='range', index=df.index)
    
    new_indicator_series['dividend_yield'] = pd.Series(info.get("dividendYield", 0) * 100, index=df.index)
    new_indicator_series['dividend_yield_signal'] = create_signal(new_indicator_series['dividend_yield'], method='range', index=df.index)
    
    new_indicator_series['roe'] = pd.Series(info.get("returnOnEquity", np.nan), index=df.index)
    new_indicator_series['roe_signal'] = create_signal(new_indicator_series['roe'], method='range', index=df.index)
    
    new_indicator_series['roce'] = pd.Series(info.get("returnOnCapitalEmployed", np.nan), index=df.index)
    new_indicator_series['roce_signal'] = create_signal(new_indicator_series['roce'], method='range', index=df.index)
    
    new_indicator_series['revenue_growth'] = pd.Series(info.get("revenueGrowth", np.nan) * 100, index=df.index)
    new_indicator_series['revenue_growth_signal'] = create_signal(new_indicator_series['revenue_growth'], method='range', index=df.index)
    
    new_indicator_series['net_profit_margin'] = pd.Series(info.get("netMargins", np.nan) * 100, index=df.index)
    new_indicator_series['net_profit_margin_signal'] = create_signal(new_indicator_series['net_profit_margin'], method='range', index=df.index)
    
    new_indicator_series['de_ratio'] = pd.Series(info.get("debtToEquity", np.nan), index=df.index)
    new_indicator_series['de_ratio_signal'] = create_signal(new_indicator_series['de_ratio'], method='range', index=df.index)
    
    new_indicator_series['current_ratio'] = pd.Series(info.get("currentRatio", np.nan), index=df.index)
    new_indicator_series['current_ratio_signal'] = create_signal(new_indicator_series['current_ratio'], method='range', index=df.index)
    
    new_indicator_series['interest_coverage_ratio'] = pd.Series(info.get("ebitdaMargins", np.nan), index=df.index)
    new_indicator_series['interest_coverage_ratio_signal'] = create_signal(new_indicator_series['interest_coverage_ratio'], method='range', index=df.index)
    
    new_indicator_series['ev_ebitda'] = pd.Series(calculate_ev_ebitda(info), index=df.index)
    new_indicator_series['ev_ebitda_signal'] = create_signal(new_indicator_series['ev_ebitda'], method='range', index=df.index)

    # Macro & Sentiment Indicators (placeholders in info)
    new_indicator_series['nifty_trend'] = pd.Series(calculate_nifty_trend(), index=df.index)
    new_indicator_series['nifty_trend_signal'] = new_indicator_series['nifty_trend'] # This is a direct copy of categorical trend
    
    new_indicator_series['fii_dii_trend'] = pd.Series(calculate_fii_dii_trend(), index=df.index)
    new_indicator_series['fii_dii_trend_signal'] = new_indicator_series['fii_dii_trend'] # Direct copy

    # Additional placeholder columns from info
    for col in ['sectoral_index_trend', 'gdp_growth', 'cpi_inflation', 'rbi_repo_rate',
                'corp_earnings', 'put_call_ratio', 'india_vix', 'open_interest',
                'advance_decline_ratio', 'social_sentiment', 'retail_vs_institutional',
                'arima_signal', 'lstm_signal', 'rf_gb_prediction', 'cluster_signal',
                'rl_position_sizing']:
        val = info.get(col, np.nan)
        # Create a Series from the scalar value, ensuring it has the correct index
        series_val = pd.Series(val, index=df.index)
        new_indicator_series[col] = series_val
        
        # Only create signal if the series is not all NaN and has unique values
        if not pd.isna(series_val).all() and series_val.nunique(dropna=True) > 1:
            new_indicator_series[f"{col}_signal"] = create_signal(series_val, method='range', index=df.index)
        else:
            new_indicator_series[f"{col}_signal"] = pd.Series(["Unknown"] * len(df), index=df.index)

    # Create the indicators_df from the collected series in one go
    indicators_df = pd.DataFrame(new_indicator_series)
    
    # Concatenate the original DataFrame with the newly calculated indicators
    # This ensures no duplication of original columns like 'close'
    df = pd.concat([df, indicators_df], axis=1)
    return df

def generate_overall_signal(df):
    """
    Generates an overall Buy/Sell/Hold signal based on the analysis of all other signals.
    Args:
        df (pd.DataFrame): DataFrame containing all stock data and signals.
    Returns:
        pd.Series: A Series with 'Buy', 'Sell', or 'Hold' for each row.
    """
    # Define signal columns to consider for overall signal generation
    signal_columns = [col for col in df.columns if col.endswith('_signal') and col != 'overall_signal']
    overall_signals = []
    for index, row in df.iterrows():
        score = 0
        for signal_col in signal_columns:
            value = row.get(signal_col, 'Unknown')
            if value in ['Bullish', 'High', 'Strong Bullish']:
                score += 1
            elif value in ['Bearish', 'Low', 'Strong Bearish']:
                score -= 1
        
        # Determine overall signal based on score
        if score > 5: # Threshold for "Buy"
            overall_signals.append("Buy")
        elif score < -5: # Threshold for "Sell"
            overall_signals.append("Sell")
        else:
            overall_signals.append("Hold")
    
    return pd.Series(overall_signals, index=df.index)

def calculate_recommendation_prices(df):
    """
    Calculates entry, exit, and target prices based on the overall_signal for each data point.
    Args:
        df (pd.DataFrame): DataFrame containing stock data and overall_signal.
    Returns:
        pd.DataFrame: Original DataFrame with 'entry_price', 'exit_price', 'target_price' columns added.
    """
    # Initialize new columns with None
    df['entry_price'] = None
    df['exit_price'] = None
    df['target_price'] = None

    if df.empty:
        return df

    # Iterate through each row to calculate recommendation prices
    for index, row in df.iterrows():
        current_close = row['close']
        overall_signal = row['overall_signal']

        if overall_signal == 'Buy':
            df.loc[index, 'entry_price'] = round(current_close, 2)
            df.loc[index, 'target_price'] = round(current_close * 1.10, 2)  # 10% upside target
            df.loc[index, 'exit_price'] = round(current_close * 0.95, 2)   # 5% stop loss
        elif overall_signal == 'Sell':
            # For a 'Sell' signal, target price could be for exiting a long position, or a short-selling target.
            # We'll assume exiting a long position target and a stop loss for that.
            df.loc[index, 'target_price'] = round(current_close * 0.90, 2) # 10% downside target for exiting long
            df.loc[index, 'exit_price'] = round(current_close * 1.05, 2)  # 5% stop loss for long if holding
        # If 'Hold', recommendation prices remain None by default

    return df

# Main function to fetch and process data
def fetch_and_process_data(symbol, intervals):
    all_data = []
    
    # Try to load data from CSV first
    try:
        csv_file_name = f"{symbol.replace('.NS','')}signalrecommendationdata.csv" # Updated CSV name
        if os.path.exists(csv_file_name):
            # Ensure 'timestamp' is parsed as datetime and other data types are handled
            df_from_csv = pd.read_csv(csv_file_name, index_col=False, parse_dates=['timestamp'])
            print(f"✅ Loaded data from CSV: {csv_file_name}")
            
            # Process timestamps for loaded CSV data
            if 'timestamp' in df_from_csv.columns:
                df_from_csv['timestamp'] = pd.to_datetime(df_from_csv['timestamp'])
                # Localize to UTC if naive, then convert to Asia/Kolkata
                df_from_csv['timestamp'] = df_from_csv['timestamp'].dt.tz_localize('UTC', errors='coerce').dt.tz_convert(IST) if df_from_csv['timestamp'].dt.tz is None else df_from_csv['timestamp'].dt.tz_convert(IST)
            else:
                print("⚠️ 'timestamp' column not found in CSV after loading. This might indicate an issue with CSV saving/loading.")
            
            # Apply 15:30:00 timestamp to 1d data loaded from CSV
            df_1d_csv = df_from_csv[df_from_csv['interval'] == '1d'].copy()
            if not df_1d_csv.empty:
                market_close_time_obj = time(15, 30, 0)
                df_1d_csv['timestamp'] = df_1d_csv['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
                # Add the new 'candle_time' column for 1d data
                df_1d_csv['candle_time'] = df_1d_csv['timestamp'].dt.strftime('%H:%M:%S')
                print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for loaded CSV data of {symbol}.")
                all_data.append(df_1d_csv)
            
            # Filter 15m data loaded from CSV to market hours
            df_15m_csv = df_from_csv[df_from_csv['interval'] == '15m'].copy()
            if not df_15m_csv.empty:
                market_start_time_obj = time(9, 15, 0)
                market_close_time_obj = time(15, 30, 0)
                df_15m_csv = df_15m_csv[(df_15m_csv['timestamp'].dt.time >= market_start_time_obj) &
                                         (df_15m_csv['timestamp'].dt.time <= market_close_time_obj)]
                if not df_15m_csv.empty:
                    # Add the new 'candle_time' column for 15m data
                    df_15m_csv['candle_time'] = df_15m_csv['timestamp'].dt.strftime('%H:%M:%S')
                    print(f"✅ Loaded and filtered 15m data from CSV for {symbol}")
                    all_data.append(df_15m_csv)
                else:
                    print(f"⚠️ 15m data from CSV for {symbol} was empty after filtering to market hours.")
        else:
            print(f"⚠️ CSV file not found: {csv_file_name}. Fetching fresh data for {symbol}...")
        
    except Exception as e:
        print(f"❌ Error loading CSV: {e}. Fetching fresh data for {symbol}...")
        all_data = [] # Clear all_data to force fresh download

    # Determine which intervals still need to be fetched
    fetched_intervals = {df_item['interval'].iloc[0] for df_item in all_data} if all_data else set()

    for interval in intervals:
        if interval in fetched_intervals:
            print(f"Skipping {interval} data fetch as it was loaded from CSV.")
            continue

        period = "6mo" if interval == "1d" else "60d" # Period for yfinance download
        print(f"Fetching {symbol} data for interval {interval}...")
        
        # Download data from yfinance
        df = yf.download(symbol, interval=interval, period=period, progress=False, auto_adjust=False)
        
        if df.empty:
            print(f"⚠️ No data found for interval: {interval}. Skipping.")
            continue
        
        # Standardize column names: convert to lowercase, replace spaces with underscores
        new_cols = []
        for col in df.columns:
            if isinstance(col, tuple):
                col_name = col[0].strip().lower().replace(" ", "_")
            else:
                col_name = col.strip().lower().replace(" ", "_")
            new_cols.append(col_name)
        df.columns = new_cols

        if 'close' not in df.columns:
            print(f"❌ 'close' column not found in downloaded data for {symbol} at interval {interval}. Skipping.")
            continue

        # Handle timestamp and timezone conversion
        if isinstance(df.index, pd.DatetimeIndex):
            # Localize to UTC if naive, then convert to Asia/Kolkata
            df['timestamp'] = df.index.tz_localize('UTC').tz_convert(IST) if df.index.tz is None else df.index.tz_convert(IST)
            
            # Specific handling for 1d data to set timestamp to 15:30:00 IST
            if interval == '1d':
                market_close_time_obj = time(15, 30, 0)
                # Create a new datetime object with the date from the original timestamp and the desired time in IST
                df['timestamp'] = df['timestamp'].apply(lambda dt: IST.localize(datetime(dt.year, dt.month, dt.day, market_close_time_obj.hour, market_close_time_obj.minute, market_close_time_obj.second)))
                print(f"ℹ️ Set 1d timestamps to 15:30:00 IST for {symbol}.")
            # Filter intraday data to market hours if applicable
            elif interval in ['1m', '2m', '5m', '15m', '30m', '60m', '90m']:
                market_start_time_obj = time(9, 15, 0)
                market_close_time_obj = time(15, 30, 0)
                df = df[(df['timestamp'].dt.time >= market_start_time_obj) &
                        (df['timestamp'].dt.time <= market_close_time_obj)]
                if df.empty:
                    print(f"⚠️ No intraday data available in market hours (09:15–15:30) for {symbol}. Skipping interval.")
                    continue
        else:
            print(f"❌ Expected datetime index not found for {symbol} at interval {interval}. Skipping.")
            continue
        
        # Add the new 'candle_time' column
        df['candle_time'] = df['timestamp'].dt.strftime('%H:%M:%S')

        # Fetch stock info (fundamental data)
        ticker_obj = yf.Ticker(symbol)
        info = ticker_obj.info # Fetch info once per symbol
        
        # Calculate indicators and add them to the DataFrame
        df = calculate_indicators(df, info)
        
        # Add symbol and interval columns
        df['symbol'] = symbol
        df['interval'] = interval

        # Add the new overall_signal column
        df['overall_signal'] = generate_overall_signal(df)
        
        # Calculate and add recommendation prices for ALL rows
        df = calculate_recommendation_prices(df)

        # Convert data types for better Supabase compatibility
        df = df.convert_dtypes()
        for col in df.columns:
            if df[col].dtype.name == 'Int64': # Pandas nullable integer type
                df[col] = df[col].astype('float64')
        
        all_data.append(df)
    
    # Process and save data if any was collected
    if not all_data:
        print("❌ No data collected for any interval. Aborting.")
    else:
        final_df = pd.concat(all_data)
        
        # Remove any potential duplicate columns (like '_signal_signal')
        final_df = final_df.loc[:, ~final_df.columns.str.endswith('_signal_signal')]
        
        # --- Prepare DataFrame for CSV saving ---
        # Create a copy to remove timezone info for CSV, while keeping original for Supabase
        df_for_csv = final_df.copy()
        # Remove timezone information before saving to CSV for simpler storage
        # The time is already correctly set to IST 15:30:00 or filtered for intraday
        df_for_csv['timestamp'] = df_for_csv['timestamp'].dt.tz_localize(None)
        # Save to CSV, removing the index column
        df_for_csv.to_csv(f"{symbol.replace('.NS','')}signalrecommendationdata.csv", index=False)
        print("✅ Combined CSV saved (without index).")
        
        # --- Upload to Supabase - ACTIVATED ---
        df_for_supabase = final_df.copy() # Make a copy for Supabase upload
        
        # The 'df_for_supabase' still has timezone-aware timestamps (IST) which is good for timestamptz
        upload_to_supabase(df_for_supabase, SUPABASE_TABLE)
        print("✅ Data uploaded to Supabase.")
        
        # Print the recommendations for the latest data point of each interval
        print("\n--- Latest Recommendation Prices ---")
        for df_item in all_data:
            if not df_item.empty:
                last_row = df_item.iloc[-1]
                print(f"Symbol: {last_row['symbol']}, Interval: {last_row['interval']}, Timestamp: {last_row['timestamp']}")
                print(f"Overall Signal: {last_row['overall_signal']}")
                print(f"Entry Price: {last_row['entry_price']}")
                print(f"Exit Price: {last_row['exit_price']}")
                print(f"Target Price: {last_row['target_price']}")
                print("-" * 30)


def stock_signal(symbol="ADANIENT.NS", intervals=["1d", "15m"]):
    return fetch_and_process_data(symbol, intervals)

# Example usage:
if __name__ == "__main__":
    # Define the list of symbols you want to analyze
    symbols_to_analyze = [
        "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
        "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
        "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
    ]
    intervals_to_analyze = ["1d", "15m"] 

    print(f"Starting analysis for {len(symbols_to_analyze)} symbols across intervals: {intervals_to_analyze}\n")
    for symbol in symbols_to_analyze:
        print(f"--- Processing {symbol} ---")
        stock_signal(symbol, intervals_to_analyze)
        print(f"--- Finished processing {symbol} ---\n")
    print("All symbol analysis complete!")
