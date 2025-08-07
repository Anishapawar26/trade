import yfinance as yf
import pandas as pd
import requests
import json

# === Configuration ===
symbols = [
    "HDFCBANK.NS", "RELIANCE.NS", "TCS.NS", "JIOFIN.NS", "INDUSINDBK.NS",
    "APOLLOHOSP.NS", "ADANIENT.NS", "ULTRACEMCO.NS", "NTPC.NS",
    "JSWSTEEL.NS", "WIPRO.NS", "SUNPHARMA.NS"
]
intervals = ["15m", "1d"]
periods = {"15m": "60d", "1d": "60d"}

# === Supabase Configuration ===
SUPABASE_URL = "https://disidonzaphwtmcfvooh.supabase.co"
SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRpc2lkb256YXBod3RtY2Z2b29oIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE4NzE0NjcsImV4cCI6MjA2NzQ0NzQ2N30.QlsvWm6-LJiH_luSvlEEK16NEqs41KAooYUVTyVCZEc"
SUPABASE_TABLE = "stocks_olhcv_100_days"
SUPABASE_HEADERS = {
    "apikey": SUPABASE_API_KEY,
    "Authorization": f"Bearer {SUPABASE_API_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=merge-duplicates"
}

def fetch_symbol_data(symbol: str, interval: str) -> pd.DataFrame:
    print(f"📥 Downloading {interval} data for: {symbol}")
    try:
        df = yf.download(symbol, interval=interval, period=periods[interval], progress=False)

        if df.empty:
            print(f"⚠️ No data for {symbol} ({interval})")
            return None

        df = df.reset_index()
        df.columns = [col[0].lower() if isinstance(col, tuple) else col.lower() for col in df.columns]

        if 'datetime' not in df.columns:
            if 'date' in df.columns:
                df.rename(columns={'date': 'datetime'}, inplace=True)
            else:
                print(f"⚠️ Skipping {symbol} ({interval}): No datetime or date column")
                return None

        df['datetime'] = pd.to_datetime(df['datetime'])

        if df['datetime'].dt.tz is None or df['datetime'].dt.tz is pd.NaT:
            df['datetime'] = df['datetime'].dt.tz_localize('UTC')

        df['datetime'] = df['datetime'].dt.tz_convert('Asia/Kolkata')

        if interval == "15m":
            before_count = len(df)
            df = df[
                (df['datetime'].dt.dayofweek < 5) &
                (df['datetime'].dt.time >= pd.to_datetime("09:15").time()) &
                (df['datetime'].dt.time <= pd.to_datetime("15:30").time())
            ]
            print(f"✅ Filtered: {before_count} ➝ {len(df)} rows between 9:15–15:30 IST")

        df['symbol'] = symbol
        df['candle_time'] = interval
        df = df[['symbol', 'datetime', 'open', 'high', 'low', 'close', 'volume', 'candle_time']]
        return df

    except Exception as e:
        print(f"⚠️ Error fetching data for {symbol} ({interval}): {e}")
        return None

def fetch_all_data(symbols):
    all_data = []
    for symbol in symbols:
        for interval in intervals:
            df = fetch_symbol_data(symbol, interval)
            if df is not None:
                all_data.append(df)

    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)
        print(f"\n✅ Final DataFrame shape: {final_df.shape}")
        return final_df
    else:
        print("❌ No data collected.")
        return pd.DataFrame()

def upload_to_supabase(df: pd.DataFrame):
    if df.empty:
        print("❌ No data to upload to Supabase.")
        return

    try:
        df['datetime'] = df['datetime'].astype(str)
        records = df.to_dict(orient="records")
        batch_size = 500

        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]

            response = requests.post(
                f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE}?on_conflict=symbol,datetime,candle_time",
                headers=SUPABASE_HEADERS,
                data=json.dumps(batch)
            )

            if response.status_code not in [200, 201]:
                print(f"❌ Supabase upload error: {response.status_code} {response.text}")
            else:
                print(f"✅ Uploaded records {i} to {i + len(batch)}")

    except Exception as e:
        print(f"❌ Exception during Supabase upload: {e}")

def run_olhcv_fetch():
    print("🚀 Fetching OHLCV data and uploading to Supabase...")
    df = fetch_all_data(symbols)
    upload_to_supabase(df)
    print("🏁 Task completed.")
    return {"status": "success", "message": "OHLCV data uploaded to Supabase"}
