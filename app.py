import datetime
import io
import json
import os
import re
import uuid
import xml.etree.ElementTree as ET
import sqlite3
import time
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st
import streamlit.components.v1 as components

# --- १. पेज कॉन्फिगरेशन आणि CSS (TradingView Look) ---
st.set_page_config(
    page_title="Upstox Option Terminal Pro (TradingView Style)",
    page_icon="📈",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #131722; color: #d1d4dc; }
    .stMetric { background-color: #1e222d; padding: 12px; border-radius: 6px; border: 1px solid #2a2e3d; }
    dataframe, table, th, td { font-size: 16px !important; }
    .stDataFrame { font-size: 16px !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- १.२ Indian Standard Time Live Clock (ब्राउझर-साईड JS — दर सेकंदाला टिक होते) ---
components.html(
    """
    <div id="ist-clock" style="
        font-family: 'Trebuchet MS', Arial, sans-serif;
        background-color: #1e222d;
        border: 1px solid #2a2e3d;
        border-radius: 6px;
        padding: 10px 16px;
        display: flex;
        align-items: center;
        gap: 14px;
        color: #d1d4dc;
        width: fit-content;
    ">
        <span style="font-size: 20px;">🕐</span>
        <div>
            <div style="font-size: 12px; color: #787b86; letter-spacing: 0.5px;">INDIAN STANDARD TIME (IST)</div>
            <div id="ist-time" style="font-size: 22px; font-weight: bold; color: #2962FF; font-variant-numeric: tabular-nums;">--:--:--</div>
        </div>
        <div id="ist-date" style="font-size: 13px; color: #9598a1; border-left: 1px solid #2a2e3d; padding-left: 14px;">--</div>
        <div id="market-status" style="font-size: 12px; font-weight: bold; padding: 4px 10px; border-radius: 4px;">--</div>
    </div>
    <script>
        function updateISTClock() {
            const now = new Date();
            const istString = now.toLocaleString("en-US", { timeZone: "Asia/Kolkata", hour12: false });
            const istNow = new Date(istString);

            const timeStr = istNow.toLocaleTimeString("en-IN", { hour12: false });
            const dateStr = istNow.toLocaleDateString("en-IN", { weekday: "long", day: "2-digit", month: "short", year: "numeric" });

            document.getElementById("ist-time").innerText = timeStr;
            document.getElementById("ist-date").innerText = dateStr;

            // NSE कॅश मार्केट तास: सोम-शुक्र, 09:15 - 15:30 IST
            const day = istNow.getDay();
            const mins = istNow.getHours() * 60 + istNow.getMinutes();
            const isWeekday = day >= 1 && day <= 5;
            const isMarketHours = mins >= (9 * 60 + 15) && mins <= (15 * 60 + 30);
            const statusEl = document.getElementById("market-status");

            if (isWeekday && isMarketHours) {
                statusEl.innerText = "🟢 MARKET OPEN";
                statusEl.style.backgroundColor = "rgba(8,153,129,0.15)";
                statusEl.style.color = "#089981";
            } else {
                statusEl.innerText = "🔴 MARKET CLOSED";
                statusEl.style.backgroundColor = "rgba(242,54,69,0.15)";
                statusEl.style.color = "#F23645";
            }
        }
        updateISTClock();
        setInterval(updateISTClock, 1000);
    </script>
    """,
    height=70,
)

# --- २. DATABASE SETUP ---
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DB_PATH = os.path.join(DATA_DIR, "historical_data.db")

def init_sqlite_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS day_baseline_oi (
            symbol TEXT,
            strike REAL,
            trade_date TEXT,
            initial_ce_oi INTEGER,
            initial_pe_oi INTEGER,
            PRIMARY KEY (symbol, strike, trade_date)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historical_candles (
            symbol TEXT,
            interval TEXT,
            timestamp TEXT,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume INTEGER,
            oi INTEGER,
            PRIMARY KEY (symbol, interval, timestamp)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS oi_diff_snapshots (
            symbol TEXT,
            trade_date TEXT,
            snapshot_time TEXT,
            total_call_oi INTEGER,
            total_put_oi INTEGER,
            diff INTEGER,
            delta_diff INTEGER,
            signal TEXT,
            PRIMARY KEY (symbol, trade_date, snapshot_time)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS live_trades (
            trade_id TEXT PRIMARY KEY,
            trade_date TEXT,
            symbol TEXT,
            strategy TEXT,
            short_strike REAL,
            long_strike REAL,
            short_instrument TEXT,
            long_instrument TEXT,
            lots INTEGER,
            lot_size INTEGER,
            net_credit REAL,
            max_profit REAL,
            max_loss REAL,
            sl_pnl_level REAL,
            target_pnl_level REAL,
            entry_time TEXT,
            exit_time TEXT,
            exit_reason TEXT,
            realized_pnl REAL,
            status TEXT,
            short_order_id TEXT,
            long_order_id TEXT
        )
    """)
    # legs_json / strikes_summary — Iron Condor/Butterfly सारख्या N-leg स्ट्रॅटेजीजसाठी लागणारे नवीन कॉलम्स.
    # आधीपासून अस्तित्वात असलेल्या DB फाईलवरही सुरक्षितपणे चालण्यासाठी ALTER TABLE + try/except वापरले आहे.
    for col_def in ["legs_json TEXT", "strikes_summary TEXT", "mode TEXT", "trading_style TEXT"]:
        try:
            cursor.execute(f"ALTER TABLE live_trades ADD COLUMN {col_def}")
        except sqlite3.OperationalError:
            pass  # कॉलम आधीच अस्तित्वात आहे
    try:
        cursor.execute("ALTER TABLE oi_diff_snapshots ADD COLUMN underlying_price REAL")
    except sqlite3.OperationalError:
        pass  # कॉलम आधीच अस्तित्वात आहे

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_log (
            order_id TEXT,
            trade_id TEXT,
            symbol TEXT,
            mode TEXT,
            instrument_key TEXT,
            strike REAL,
            option_type TEXT,
            transaction_type TEXT,
            order_type TEXT,
            quantity INTEGER,
            price REAL,
            trigger_price REAL,
            status TEXT,
            tag TEXT,
            placed_at TEXT
        )
    """)
    conn.commit()
    conn.close()

init_sqlite_db()


def log_order(order_id, trade_id, symbol, mode, order_dict, status):
    """खऱ्या ब्रोकर टर्मिनलसारखं — प्रत्येक ऑर्डर (leg) चा एक कायमचा रेकॉर्ड ठेवणे, Orders टॅबसाठी."""
    try:
        instrument_key = order_dict.get("instrument_token", "")
        strike = None
        option_type = None
        if "|" in instrument_key:
            # instrument key मधून काही उपयुक्त माहिती काढता आली तर काढणे (अनिवार्य नाही, फक्त प्रदर्शनासाठी)
            pass
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO order_log
               (order_id, trade_id, symbol, mode, instrument_key, strike, option_type, transaction_type,
                order_type, quantity, price, trigger_price, status, tag, placed_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                order_id, trade_id, symbol, mode, instrument_key, strike, option_type,
                order_dict.get("transaction_type"), order_dict.get("order_type"),
                order_dict.get("quantity"), order_dict.get("price"), order_dict.get("trigger_price"),
                status, order_dict.get("tag"), datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass  # ऑर्डर लॉगिंग अयशस्वी झाली तरी मुख्य ऑर्डर-प्लेसमेंट थांबता कामा नये


def log_orders_batch(order_ids, trade_id, symbol, mode, orders, status="COMPLETE"):
    """एका ऑर्डर-सेटमधील प्रत्येक leg साठी log_order() कॉल करणे."""
    for i, o in enumerate(orders):
        oid = order_ids[i] if i < len(order_ids) else f"UNKNOWN-{i}"
        log_order(oid, trade_id, symbol, mode, o, status)


def save_candles_to_db(symbol, interval, df):
    if df.empty:
        return
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    for _, row in df.iterrows():
        ts_str = str(row["timestamp"])
        cursor.execute("""
            INSERT OR REPLACE INTO historical_candles (symbol, interval, timestamp, open, high, low, close, volume, oi)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (symbol, interval, ts_str, float(row["open"]), float(row["high"]), float(row["low"]), float(row["close"]), int(row.get("volume", 0)), int(row.get("oi", 0))))
    conn.commit()
    conn.close()

def load_candles_from_db(symbol, interval):
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT timestamp, open, high, low, close, volume, oi FROM historical_candles WHERE symbol=? AND interval=? ORDER BY timestamp ASC"
    df = pd.read_sql_query(query, conn, params=(symbol, interval))
    conn.close()
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df

# --- ३. TECHNICAL CALCULATIONS ---


def calculate_rsi(df, period=14):
    delta = df["close"].diff()
    gain = delta.where(delta > 0, 0).rolling(window=period, min_periods=1).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period, min_periods=1).mean()
    rs = gain / loss.replace(0, 1e-10)
    return 100 - (100 / (1 + rs))


def calculate_supertrend(df, period=10, multiplier=3):
    """
    ATR-आधारित Supertrend. रिटर्न: (supertrend_series, direction_series)
    direction: 1 = अपट्रेंड (bullish), -1 = डाऊनट्रेंड (bearish)
    """
    if df.empty or len(df) < period + 1:
        return pd.Series(dtype=float), pd.Series(dtype=int)

    high, low, close = df["high"], df["low"], df["close"]
    prev_close = close.shift(1)

    tr = pd.concat([
        (high - low),
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    hl2 = (high + low) / 2
    upper_band = hl2 + multiplier * atr
    lower_band = hl2 - multiplier * atr

    final_upper = upper_band.copy()
    final_lower = lower_band.copy()
    direction = pd.Series(1, index=df.index)
    supertrend = pd.Series(0.0, index=df.index)

    for i in range(1, len(df)):
        if close.iloc[i - 1] <= final_upper.iloc[i - 1]:
            final_upper.iloc[i] = min(upper_band.iloc[i], final_upper.iloc[i - 1])
        else:
            final_upper.iloc[i] = upper_band.iloc[i]

        if close.iloc[i - 1] >= final_lower.iloc[i - 1]:
            final_lower.iloc[i] = max(lower_band.iloc[i], final_lower.iloc[i - 1])
        else:
            final_lower.iloc[i] = lower_band.iloc[i]

        if close.iloc[i] > final_upper.iloc[i]:
            direction.iloc[i] = 1
        elif close.iloc[i] < final_lower.iloc[i]:
            direction.iloc[i] = -1
        else:
            direction.iloc[i] = direction.iloc[i - 1]

        supertrend.iloc[i] = final_lower.iloc[i] if direction.iloc[i] == 1 else final_upper.iloc[i]

    return supertrend, direction


def resample_to_1h(df_30m):
    """30-मिनिटांच्या candles वरून 1H (1 तासाचे) OHLC candles तयार करणे (Supertrend Engine साठी)."""
    if df_30m.empty:
        return df_30m
    d = df_30m.set_index("timestamp")
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum", "oi": "last"}
    d_1h = d.resample("1h", label="left", closed="left").agg(agg).dropna(subset=["open"]).reset_index()
    return d_1h


# --- Intraday वि Swing साठी वेगवेगळे टाईमफ्रेम — दोन्हीसाठी सिग्नल लॉजिक तेच (Direction Engine, Market
# Structure, Credit Spread निवड) असते, पण कोणत्या टाईमफ्रेमवर ते चालवायचे हे style नुसार बदलते:
# Intraday ने त्याच दिवसात react व्हायला हवं (जलद टाईमफ्रेम्स), Swing ने अनेक दिवसांच्या आवाजाकडे
# दुर्लक्ष करून फक्त मोठ्या स्ट्रक्चरवर चालायला हवं (मंद टाईमफ्रेम्स). ---
TIMEFRAME_CONFIG = {
    "INTRADAY": {
        "structure": ("15minute", "15M"),   # Supertrend + Market Structure/Break/Pullback/Retest
        "rsi": ("5minute", "5M"),           # RSI Momentum/Divergence
        "confirm": ("1minute", "1M"),       # अंतिम पुष्टीकरण कँडल
    },
    "SWING": {
        "structure": ("day", "Daily"),
        "rsi": ("1hour", "1H"),
        "confirm": ("1hour", "1H"),
    },
}


def fetch_timeframe_df(access_token, symbol, spot, interval_key):
    """
    'interval_key' नुसार योग्य पद्धतीने candles मिळवणे. '1hour' साठी थेट API कॉल न करता (तो पॅरामीटर
    Upstox कडून verified नाही) 30-मिनिटांचा डेटा resample करून तयार केला जातो — आधीच वापरलेली, सुरक्षित पद्धत.
    """
    if interval_key == "1hour":
        df_30m = fetch_candles(access_token, symbol, spot, interval="30minute")
        return resample_to_1h(df_30m)
    return fetch_candles(access_token, symbol, spot, interval=interval_key)






# --- ४. FETCH HISTORICAL / MULTI-YEAR CANDLES ENGINE ---
# --- हिस्टॉरिकल आणि आजचा लाईव्ह डेटा एकाच वेळी मिळवणारे अचूक इंजिन ---

# --- लाईव्ह आणि हिस्टॉरिकल डेटा मिळवणारे अचूक इंट्राडे चार्ट इंजिन ---
import urllib.parse

def fetch_candles(access_token, symbol, current_spot, interval="30minute", lookback_days=400):
    """
    किमान `lookback_days` (डीफॉल्ट ४००, म्हणजे ३६५+ दिवसांचा बफर) इतका इतिहास मिळवणारे इंजिन.
    Upstox चा प्रत्येक API कॉल ठराविक तारीख-रेंजच पुरवतो, त्यामुळे संपूर्ण कालावधी
    लहान "chunks" मध्ये विभागून, प्रत्येक chunk साठी वेगळा कॉल करून सर्व candles जोडले जातात.
    """
    try:
        allowed_intervals = ["1minute", "5minute", "15minute", "30minute", "day"]
        if interval not in allowed_intervals:
            interval = "30minute"

        instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
        encoded_key = urllib.parse.quote(instrument_key, safe="")

        interval_map = {
            "1minute": ("minutes", "1"),
            "5minute": ("minutes", "5"),
            "15minute": ("minutes", "15"),
            "30minute": ("minutes", "30"),
            "day": ("days", "1"),
        }
        unit, val = interval_map[interval]

        # प्रत्येक इंटरव्हलसाठी एका API कॉलमध्ये सुरक्षितपणे किती दिवस मागवायचे
        # (Upstox v3 अतिशय मोठ्या रेंजसाठी काहीवेळा त्रुटी देतो, म्हणून intraday इंटरव्हल्ससाठी लहान तुकडे)
        chunk_days_map = {"1minute": 30, "5minute": 45, "15minute": 60, "30minute": 90, "day": lookback_days}
        chunk_days = chunk_days_map.get(interval, 90)

        headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}

        today = datetime.date.today()
        overall_from = today - datetime.timedelta(days=lookback_days)

        hist_candles = []
        chunk_to = today
        while chunk_to > overall_from:
            chunk_from = max(overall_from, chunk_to - datetime.timedelta(days=chunk_days))
            to_str = chunk_to.strftime("%Y-%m-%d")
            from_str = chunk_from.strftime("%Y-%m-%d")

            hist_url = f"https://api.upstox.com/v3/historical-candle/{encoded_key}/{unit}/{val}/{to_str}/{from_str}"
            try:
                res_hist = requests.get(hist_url, headers=headers, timeout=15)
                if res_hist.status_code == 200:
                    chunk_candles = res_hist.json().get("data", {}).get("candles", [])
                    hist_candles.extend(chunk_candles)
                # रेंज-मर्यादेच्या एरर्स शांतपणे वगळल्या जातात जेणेकरून जुना डेटा
                # उपलब्ध नसला तरी बाकीचा डेटा दिसत राहील
            except requests.exceptions.RequestException:
                pass

            # पुढचा (जुना) chunk — एक दिवस मागे सरकवून overlap टाळणे
            chunk_to = chunk_from - datetime.timedelta(days=1)

        # आजचा live/intraday data (V3)
        intraday_url = f"https://api.upstox.com/v3/historical-candle/intraday/{encoded_key}/{unit}/{val}"
        intraday_candles = []
        try:
            res_intra = requests.get(intraday_url, headers=headers, timeout=10)
            if res_intra.status_code == 200:
                intraday_candles = res_intra.json().get("data", {}).get("candles", [])
            else:
                st.warning(f"Intraday API failed: {res_intra.status_code} - {res_intra.text}")
        except requests.exceptions.RequestException as e:
            st.warning(f"Intraday API अपवाद: {str(e)}")

        all_candles = hist_candles + intraday_candles

        if not all_candles:
            return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume", "oi", "rsi"])

        df_candles = pd.DataFrame(all_candles, columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
        df_candles["timestamp"] = pd.to_datetime(df_candles["timestamp"])

        # सर्व chunks + intraday मध्ये overlap होणारे duplicate timestamps काढून टाकणे
        df_candles = df_candles.drop_duplicates(subset="timestamp").sort_values("timestamp").reset_index(drop=True)

        for col in ["open", "high", "low", "close", "volume", "oi"]:
            df_candles[col] = pd.to_numeric(df_candles[col], errors="coerce")

        df_candles["rsi"] = calculate_rsi(df_candles)

        return df_candles

    except Exception as e:
        st.error(f"⚠️ एरर आला: {str(e)}")
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume", "oi", "rsi"])


def fetch_long_history(access_token, symbol="NIFTY", years=20, chunk_years=3, progress_callback=None):
    """
    Upstox च्या V3 Historical Candle API नुसार Daily डेटा जानेवारी 2000 पासून उपलब्ध आहे — त्यामुळे
    जास्तीत जास्त 'years' वर्षांचा (किंवा जानेवारी 2000 पर्यंत, जे आधी येईल ते) Daily डेटा मागवता येतो.
    एका मोठ्या रिक्वेस्टऐवजी (जी response-size मर्यादेवर आदळू शकते) chunk_years च्या छोट्या तुकड्यांत मागवलं जातं.
    """
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    encoded_key = urllib.parse.quote(instrument_key, safe="")
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}

    today = datetime.date.today()
    earliest_available = datetime.date(2000, 1, 1)
    target_start = max(earliest_available, today - datetime.timedelta(days=years * 365))

    all_candles = []
    chunk_end = today
    total_span_days = (today - target_start).days or 1
    while chunk_end > target_start:
        chunk_start = max(target_start, chunk_end - datetime.timedelta(days=chunk_years * 365))
        url = f"https://api.upstox.com/v3/historical-candle/{encoded_key}/days/1/{chunk_end.strftime('%Y-%m-%d')}/{chunk_start.strftime('%Y-%m-%d')}"
        try:
            res = requests.get(url, headers=headers, timeout=25)
            if res.status_code == 200:
                candles = res.json().get("data", {}).get("candles", [])
                all_candles.extend(candles)
        except requests.exceptions.RequestException:
            pass  # हा chunk अयशस्वी झाला तरी बाकीचे चालू ठेवणे

        if progress_callback:
            done_days = (today - chunk_start).days
            progress_callback(min(done_days / total_span_days, 1.0), chunk_start, chunk_end)

        chunk_end = chunk_start - datetime.timedelta(days=1)

    if not all_candles:
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])

    df = pd.DataFrame(all_candles, columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.drop_duplicates(subset="timestamp").sort_values("timestamp").reset_index(drop=True)
    for col in ["open", "high", "low", "close", "volume", "oi"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def fetch_candles_date_range(access_token, symbol, interval, from_date, to_date):
    """
    दिलेल्या अचूक (from_date ते to_date) कालावधीसाठी candles मागवणे — fetch_candles() नेहमी 'आजपर्यंत'
    मागे मोजतं, पण इथे भूतकाळातील कोणताही निश्चित कालावधी (आजपासून सुरू न होणाराही) निवडता येतो —
    Backtest मध्ये युजरने दिलेल्या date range साठी आवश्यक.
    """
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    encoded_key = urllib.parse.quote(instrument_key, safe="")
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}

    interval_map = {
        "1minute": ("minutes", "1"), "5minute": ("minutes", "5"), "15minute": ("minutes", "15"),
        "30minute": ("minutes", "30"), "day": ("days", "1"),
    }
    unit, val = interval_map.get(interval, ("days", "1"))
    chunk_days_map = {"1minute": 30, "5minute": 45, "15minute": 60, "30minute": 90, "day": 1095}
    chunk_days = chunk_days_map.get(interval, 90)

    all_candles = []
    chunk_end = to_date
    while chunk_end > from_date:
        chunk_start = max(from_date, chunk_end - datetime.timedelta(days=chunk_days))
        url = f"https://api.upstox.com/v3/historical-candle/{encoded_key}/{unit}/{val}/{chunk_end.strftime('%Y-%m-%d')}/{chunk_start.strftime('%Y-%m-%d')}"
        try:
            res = requests.get(url, headers=headers, timeout=20)
            if res.status_code == 200:
                candles = res.json().get("data", {}).get("candles", [])
                all_candles.extend(candles)
        except requests.exceptions.RequestException:
            pass  # हा chunk अयशस्वी झाला तरी बाकीचे चालू ठेवणे
        chunk_end = chunk_start - datetime.timedelta(days=1)

    if not all_candles:
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])

    df = pd.DataFrame(all_candles, columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.drop_duplicates(subset="timestamp").sort_values("timestamp").reset_index(drop=True)
    for col in ["open", "high", "low", "close", "volume", "oi"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def upload_to_google_drive(file_bytes, filename, mime_type="text/csv"):
    """
    Google Drive Service Account वापरून फाईल अपलोड करणे.
    सेटअप (.streamlit/secrets.toml):
        [gdrive]
        service_account_json = '''<संपूर्ण service account JSON की इथे>'''
        folder_id = "<target Drive फोल्डरचा ID>"   # ऐच्छिक — नसेल तर Drive च्या root मध्ये अपलोड होईल
    हा फोल्डर आधी त्या service account च्या ईमेल आयडीसोबत (Editor अ‍ॅक्सेससह) शेअर केलेला असणे आवश्यक आहे,
    अन्यथा अपलोड अयशस्वी होईल (service account कडे स्वतःची कोणतीही Drive जागा नसते).
    """
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaInMemoryUpload

        gdrive_cfg = st.secrets.get("gdrive", {})
        sa_json_str = gdrive_cfg.get("service_account_json")
        if not sa_json_str:
            return False, "Streamlit secrets मध्ये [gdrive] service_account_json सापडला नाही."
        sa_info = json.loads(sa_json_str)
        folder_id = gdrive_cfg.get("folder_id")

        creds = service_account.Credentials.from_service_account_info(
            sa_info, scopes=["https://www.googleapis.com/auth/drive.file"]
        )
        service = build("drive", "v3", credentials=creds)
        file_metadata = {"name": filename}
        if folder_id:
            file_metadata["parents"] = [folder_id]
        media = MediaInMemoryUpload(file_bytes, mimetype=mime_type, resumable=True)
        uploaded = service.files().create(body=file_metadata, media_body=media, fields="id, webViewLink").execute()
        return True, uploaded.get("webViewLink") or uploaded.get("id")
    except ImportError:
        return False, "Google Drive लायब्ररी उपलब्ध नाहीत — requirements.txt मध्ये 'google-api-python-client', 'google-auth' जोडा."
    except Exception as e:
        return False, f"अपलोड अयशस्वी: {e}"




# --- ५. FETCH OPTION CHAIN ---
def fetch_upstox_option_chain(access_token, symbol, expiry_index=0):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
    
    try:
        expiry_url = f"https://api.upstox.com/v2/option/contract?instrument_key={requests.utils.quote(instrument_key)}"
        exp_res = requests.get(expiry_url, headers=headers, timeout=8)
        
        target_expiry = None
        if exp_res.status_code == 200:
            exp_data = exp_res.json().get("data", [])
            if exp_data:
                expiries = sorted(list(set([item.get("expiry") for item in exp_data if item.get("expiry")])))
                if expiries:
                    idx = expiry_index if expiry_index < len(expiries) else len(expiries) - 1
                    target_expiry = expiries[idx]
                    
        if not target_expiry:
            target_expiry = datetime.date.today().strftime("%Y-%m-%d")
            
        url = f"https://api.upstox.com/v2/option/chain?instrument_key={requests.utils.quote(instrument_key)}&expiry_date={target_expiry}"
        res = requests.get(url, headers=headers, timeout=8)
        
        if res.status_code == 200:
            res_json = res.json()
            data = res_json.get("data", [])
            if isinstance(data, dict):
                data = list(data.values())
            if data:
                return data, "SUCCESS"
            else:
                return None, f"API रेस्पॉन्स रिकामा आहे (Expiry: {target_expiry})"
        elif res.status_code == 401:
            return None, "Unauthorized (401): टोकन एक्सपायर किंवा चुकीचे आहे"
        else:
            return None, f"API Error Code: {res.status_code} - {res.text}"
    except Exception as e:
        return None, f"Exception: {str(e)}"


# --- ६.५ मार्केट स्ट्रक्चर, ब्रेक/पुलबॅक/रीटेस्ट, VIX, स्ट्रॅटेजी सिलेक्शन व लाईव्ह एक्झिक्युशन इंजिन ---

def find_swings(df, order=3):
    """साधी fractal swing high/low शोध पद्धत."""
    if df.empty or len(df) < order * 2 + 1:
        return [], []
    highs = df["high"].values
    lows = df["low"].values
    n = len(df)
    swing_high_idx, swing_low_idx = [], []
    for i in range(order, n - order):
        window_h = highs[i - order:i + order + 1]
        window_l = lows[i - order:i + order + 1]
        if highs[i] == window_h.max():
            swing_high_idx.append(i)
        if lows[i] == window_l.min():
            swing_low_idx.append(i)
    return swing_high_idx, swing_low_idx


def find_support_resistance_levels(df, order=3, cluster_tolerance_pct=0.3, top_n=3):
    """
    सर्व swing highs/lows एकत्र करून, जवळपासचे एकत्र (cluster) करून, touch-count नुसार सगळ्यात
    मजबूत Support (किंमतीखालचे) व Resistance (किंमतीवरचे) levels काढणे — फक्त शेवटचा swing नाही तर
    संपूर्ण इतिहासातील सगळ्यात जास्त वेळा टेस्ट झालेले levels.
    """
    if df.empty:
        return {"support": [], "resistance": [], "current_price": None}
    sh_idx, sl_idx = find_swings(df, order)
    current_price = df["close"].iloc[-1]

    def cluster_points(prices):
        if not prices:
            return []
        prices_sorted = sorted(prices)
        clusters = [[prices_sorted[0]]]
        for p in prices_sorted[1:]:
            if abs(p - clusters[-1][-1]) / clusters[-1][-1] * 100 <= cluster_tolerance_pct:
                clusters[-1].append(p)
            else:
                clusters.append([p])
        return [{"level": round(sum(c) / len(c), 2), "touches": len(c)} for c in clusters]

    high_prices = [df["high"].iloc[i] for i in sh_idx]
    low_prices = [df["low"].iloc[i] for i in sl_idx]

    resistance_clusters = sorted(
        [c for c in cluster_points(high_prices) if c["level"] > current_price],
        key=lambda c: (-c["touches"], c["level"] - current_price),
    )[:top_n]
    support_clusters = sorted(
        [c for c in cluster_points(low_prices) if c["level"] < current_price],
        key=lambda c: (-c["touches"], current_price - c["level"]),
    )[:top_n]

    return {"support": support_clusters, "resistance": resistance_clusters, "current_price": current_price}


def detect_trendline(df, swing_type="low", lookback_swings=4, order=3):
    """
    'low' -> शेवटच्या N swing lows मधून Ascending Support Trendline (उतार धन असेल तरच वैध).
    'high' -> शेवटच्या N swing highs मधून Descending Resistance Trendline (उतार ऋण असेल तरच वैध).
    सद्य किंमत या trendline च्या 'योग्य' बाजूला आहे (RESPECTED) की तिने ती तोडलीये (BROKEN) तेही सांगतो.
    चार्टवर प्रत्यक्ष रेषा काढता यावी म्हणून सुरुवातीचा (start) व शेवटचा (आताचा) बिंदूही परत केला जातो.
    """
    if df.empty:
        return None
    sh_idx, sl_idx = find_swings(df, order)
    idx_list = sl_idx if swing_type == "low" else sh_idx
    price_col = "low" if swing_type == "low" else "high"

    if len(idx_list) < 3:
        return None

    recent_idx = idx_list[-lookback_swings:]
    xs = np.array(recent_idx, dtype=float)
    ys = np.array([df[price_col].iloc[i] for i in recent_idx], dtype=float)

    slope, intercept = np.polyfit(xs, ys, 1)

    expected_slope_sign = 1 if swing_type == "low" else -1
    if np.sign(slope) != expected_slope_sign:
        return {"valid": False, "reason": "चुकीच्या दिशेचा उतार (trendline साठी अयोग्य)"}

    last_idx = len(df) - 1
    trendline_value_now = slope * last_idx + intercept
    current_close = df["close"].iloc[-1]

    if swing_type == "low":
        status = "RESPECTED" if current_close >= trendline_value_now else "BROKEN"
    else:
        status = "RESPECTED" if current_close <= trendline_value_now else "BROKEN"

    start_idx = int(recent_idx[0])
    start_value = float(slope * start_idx + intercept)

    return {
        "valid": True, "type": "ASCENDING_SUPPORT" if swing_type == "low" else "DESCENDING_RESISTANCE",
        "slope": round(float(slope), 4), "trendline_value_now": round(float(trendline_value_now), 2),
        "current_close": round(float(current_close), 2), "status": status,
        "start_idx": start_idx, "start_value": round(start_value, 2),
        "start_timestamp": df["timestamp"].iloc[start_idx] if "timestamp" in df.columns else None,
        "end_timestamp": df["timestamp"].iloc[last_idx] if "timestamp" in df.columns else None,
    }


def check_trend_signal(direction, trendline_support, trendline_resistance, sr_levels):
    """
    Trendline + Support/Resistance एकत्र करून दिशेला दोन प्रकारचं आउटपुट देणे:
    'gate_ok' (हार्ड गेट — दिशेच्या बाजूची trendline तुटली असेल तर ब्लॉक) आणि
    'caution' (सौम्य इशारा — प्रवेश एका मजबूत विरोधी S/R level च्या अगदी जवळ असेल तर, पण ब्लॉक करत नाही).
    """
    result = {"gate_ok": True, "gate_reason": "पुरेसा डेटा नाही — गेट वगळला", "caution": None}

    if direction == "BULLISH":
        if trendline_support and trendline_support.get("valid") and trendline_support["status"] == "BROKEN":
            result["gate_ok"] = False
            result["gate_reason"] = (
                f"Ascending Support Trendline तुटली आहे (किंमत {trendline_support['current_close']} < "
                f"ट्रेंडलाईन {trendline_support['trendline_value_now']})"
            )
        elif trendline_support and trendline_support.get("valid"):
            result["gate_reason"] = "Ascending Support Trendline अजूनही मान्य आहे (Respected)"

        if sr_levels and sr_levels.get("resistance"):
            nearest_res = sr_levels["resistance"][0]
            dist_pct = (nearest_res["level"] - sr_levels["current_price"]) / sr_levels["current_price"] * 100
            if dist_pct < 0.5:
                result["caution"] = f"सावधान: {nearest_res['touches']} वेळा टेस्ट झालेला Resistance ({nearest_res['level']}) फक्त {dist_pct:.2f}% वर आहे"

    elif direction == "BEARISH":
        if trendline_resistance and trendline_resistance.get("valid") and trendline_resistance["status"] == "BROKEN":
            result["gate_ok"] = False
            result["gate_reason"] = (
                f"Descending Resistance Trendline तुटली आहे (किंमत {trendline_resistance['current_close']} > "
                f"ट्रेंडलाईन {trendline_resistance['trendline_value_now']})"
            )
        elif trendline_resistance and trendline_resistance.get("valid"):
            result["gate_reason"] = "Descending Resistance Trendline अजूनही मान्य आहे (Respected)"

        if sr_levels and sr_levels.get("support"):
            nearest_sup = sr_levels["support"][0]
            dist_pct = (sr_levels["current_price"] - nearest_sup["level"]) / sr_levels["current_price"] * 100
            if dist_pct < 0.5:
                result["caution"] = f"सावधान: {nearest_sup['touches']} वेळा टेस्ट झालेला Support ({nearest_sup['level']}) फक्त {dist_pct:.2f}% खाली आहे"

    return result


def add_price_action_overlays(fig, df, row=None, col=None, order=3, show_swing_markers=True):
    """
    दिलेल्या plotly figure वर Support/Resistance levels, Trendlines व Swing High/Low markers जोडणे —
    मुख्य डॅशबोर्ड चार्ट (subplot, row/col सह) आणि PDF रिपोर्ट चार्ट (साधा figure, row/col शिवाय) दोन्हीसाठी
    वापरलेलं एकच फंक्शन, जेणेकरून लॉजिक दोनदा लिहावं लागणार नाही व दोन्हीकडे सुसंगत राहील.
    रिटर्न: (sr_levels, trendline_support, trendline_resistance) — वर्णन (description) मजकूर तयार करण्यासाठी.
    """
    if df is None or df.empty or len(df) < 10:
        return None, None, None

    sr_levels = find_support_resistance_levels(df, order=order)
    trendline_support = detect_trendline(df, swing_type="low", order=order)
    trendline_resistance = detect_trendline(df, swing_type="high", order=order)

    for s in sr_levels.get("support", []):
        fig.add_hline(
            y=s["level"], line_dash="dot", line_color="#089981", opacity=0.6, line_width=1,
            annotation_text=f"S {s['level']:.0f} ({s['touches']}x)", annotation_position="bottom left",
            annotation_font_size=9, annotation_font_color="#089981",
            row=row, col=col,
        )
    for r in sr_levels.get("resistance", []):
        fig.add_hline(
            y=r["level"], line_dash="dot", line_color="#F23645", opacity=0.6, line_width=1,
            annotation_text=f"R {r['level']:.0f} ({r['touches']}x)", annotation_position="top left",
            annotation_font_size=9, annotation_font_color="#F23645",
            row=row, col=col,
        )

    for tl in (trendline_support, trendline_resistance):
        if tl and tl.get("valid") and tl.get("start_timestamp") is not None:
            line_color = "#089981" if tl["status"] == "RESPECTED" else "#F23645"
            fig.add_shape(
                type="line",
                x0=tl["start_timestamp"], y0=tl["start_value"],
                x1=tl["end_timestamp"], y1=tl["trendline_value_now"],
                line=dict(color=line_color, width=1.6, dash="solid"),
                row=row, col=col,
            )

    if show_swing_markers:
        sh_idx, sl_idx = find_swings(df, order=order)
        if sh_idx:
            fig.add_trace(go.Scatter(
                x=[df["timestamp"].iloc[i] for i in sh_idx],
                y=[df["high"].iloc[i] for i in sh_idx],
                mode="markers", marker=dict(symbol="triangle-down", size=7, color="#F23645"),
                name="Swing High", showlegend=False,
            ), row=row, col=col)
        if sl_idx:
            fig.add_trace(go.Scatter(
                x=[df["timestamp"].iloc[i] for i in sl_idx],
                y=[df["low"].iloc[i] for i in sl_idx],
                mode="markers", marker=dict(symbol="triangle-up", size=7, color="#089981"),
                name="Swing Low", showlegend=False,
            ), row=row, col=col)

    return sr_levels, trendline_support, trendline_resistance


def describe_price_action(sr_levels, trendline_support, trendline_resistance, lang="mr"):
    """
    चार्टवर जे दाखवलंय त्याचं शब्दांत वर्णन तयार करणे — डॅशबोर्ड एक्सपांडर (lang='mr', ब्राउझर मराठी दाखवतो)
    व PDF कॅप्शन (lang='en', कारण PDF मध्ये वापरलेल्या फॉन्ट्समध्ये देवनागरी ग्लिफ्स नाहीत) या दोन्हीसाठी.
    """
    parts = []
    if lang == "en":
        if trendline_support and trendline_support.get("valid"):
            tag = "holding" if trendline_support["status"] == "RESPECTED" else "broken"
            parts.append(f"Ascending support trendline {tag} (price {trendline_support['current_close']} vs trendline {trendline_support['trendline_value_now']})")
        if trendline_resistance and trendline_resistance.get("valid"):
            tag = "holding" if trendline_resistance["status"] == "RESPECTED" else "broken"
            parts.append(f"Descending resistance trendline {tag} (price {trendline_resistance['current_close']} vs trendline {trendline_resistance['trendline_value_now']})")
        if sr_levels:
            if sr_levels.get("support"):
                parts.append("Nearest support: " + ", ".join(f"{s['level']:.0f} ({s['touches']}x tested)" for s in sr_levels["support"]))
            if sr_levels.get("resistance"):
                parts.append("Nearest resistance: " + ", ".join(f"{r['level']:.0f} ({r['touches']}x tested)" for r in sr_levels["resistance"]))
        return " | ".join(parts) if parts else "Not enough data yet (needs at least 3 swing points)."

    if trendline_support and trendline_support.get("valid"):
        tag = "✅ कायम आहे" if trendline_support["status"] == "RESPECTED" else "❌ तुटली आहे"
        parts.append(f"Ascending Support Trendline {tag} (सद्य किंमत {trendline_support['current_close']} वि. ट्रेंडलाईन {trendline_support['trendline_value_now']})")
    if trendline_resistance and trendline_resistance.get("valid"):
        tag = "✅ कायम आहे" if trendline_resistance["status"] == "RESPECTED" else "❌ तुटली आहे"
        parts.append(f"Descending Resistance Trendline {tag} (सद्य किंमत {trendline_resistance['current_close']} वि. ट्रेंडलाईन {trendline_resistance['trendline_value_now']})")
    if sr_levels:
        if sr_levels.get("support"):
            parts.append("जवळचा Support: " + ", ".join(f"{s['level']:.0f} ({s['touches']} वेळा टेस्ट)" for s in sr_levels["support"]))
        if sr_levels.get("resistance"):
            parts.append("जवळचा Resistance: " + ", ".join(f"{r['level']:.0f} ({r['touches']} वेळा टेस्ट)" for r in sr_levels["resistance"]))
    return " · ".join(parts) if parts else "पुरेसा डेटा नाही (किमान 3 swing points लागतात)."


def classify_market_structure(df, order=3, lookback_swings=4):
    """HH/HL (अपट्रेंड स्ट्रक्चर) किंवा LH/LL (डाऊनट्रेंड स्ट्रक्चर) ओळखणे."""
    sh_idx, sl_idx = find_swings(df, order)
    if len(sh_idx) < 2 or len(sl_idx) < 2:
        return {"structure": "INSUFFICIENT_DATA", "last_swing_high": None, "last_swing_low": None}

    last_highs = [df["high"].iloc[i] for i in sh_idx[-lookback_swings:]]
    last_lows = [df["low"].iloc[i] for i in sl_idx[-lookback_swings:]]
    hh = all(last_highs[i] > last_highs[i - 1] for i in range(1, len(last_highs)))
    hl = all(last_lows[i] > last_lows[i - 1] for i in range(1, len(last_lows)))
    lh = all(last_highs[i] < last_highs[i - 1] for i in range(1, len(last_highs)))
    ll = all(last_lows[i] < last_lows[i - 1] for i in range(1, len(last_lows)))

    if hh and hl:
        structure = "HH/HL (Uptrend)"
    elif lh and ll:
        structure = "LH/LL (Downtrend)"
    else:
        structure = "MIXED/RANGING"

    return {"structure": structure, "last_swing_high": last_highs[-1], "last_swing_low": last_lows[-1]}


def analyze_chart_zones(df, order=3):
    """
    कोणत्याही एका टाईमफ्रेमसाठी स्ट्रक्चर + BOS/CHoCH + Demand/Supply झोन काढणे (चार्ट अ‍ॅनोटेशनसाठी).
    BOS (Break of Structure) = प्रचलित ट्रेंडच्याच दिशेने ब्रेक (ट्रेंड सुरू राहण्याचा इशारा).
    CHoCH (Change of Character) = प्रचलित ट्रेंडच्या उलट दिशेने ब्रेक (संभाव्य रिव्हर्सलचा इशारा).
    """
    structure = classify_market_structure(df, order=order)
    result = {"structure": structure, "bos_choch": None, "demand_zone": None, "supply_zone": None}
    if df.empty or structure["structure"] == "INSUFFICIENT_DATA":
        return result

    last_close = df["close"].iloc[-1]
    last_high = structure.get("last_swing_high")
    last_low = structure.get("last_swing_low")
    prevailing = structure["structure"]

    if last_high is not None and last_close > last_high:
        if "HH/HL" in prevailing:
            result["bos_choch"] = {"type": "BOS", "direction": "bullish", "level": last_high}
        elif "LH/LL" in prevailing:
            result["bos_choch"] = {"type": "CHoCH", "direction": "bullish", "level": last_high}
        else:
            result["bos_choch"] = {"type": "Range Break", "direction": "bullish", "level": last_high}
    elif last_low is not None and last_close < last_low:
        if "LH/LL" in prevailing:
            result["bos_choch"] = {"type": "BOS", "direction": "bearish", "level": last_low}
        elif "HH/HL" in prevailing:
            result["bos_choch"] = {"type": "CHoCH", "direction": "bearish", "level": last_low}
        else:
            result["bos_choch"] = {"type": "Range Break", "direction": "bearish", "level": last_low}

    if last_low is not None:
        result["demand_zone"] = (round(last_low * 0.997, 2), round(last_low * 1.003, 2))
    if last_high is not None:
        result["supply_zone"] = (round(last_high * 0.997, 2), round(last_high * 1.003, 2))
    return result


def detect_break(df, structure_info, direction):
    """दिशेच्या बाजूने स्ट्रक्चर ब्रेक झाली का ते तपासणे."""
    if df.empty or structure_info["structure"] == "INSUFFICIENT_DATA":
        return False, None
    last_close = df["close"].iloc[-1]
    if direction == "BULLISH" and structure_info.get("last_swing_high"):
        level = structure_info["last_swing_high"]
        return last_close > level, level
    elif direction == "BEARISH" and structure_info.get("last_swing_low"):
        level = structure_info["last_swing_low"]
        return last_close < level, level
    return False, None


def detect_any_break(df, structure_info):
    """कोणत्याही दिशेने (वर किंवा खाली) स्ट्रक्चर ब्रेक झाली आहे का — Sideways पुष्टीकरणासाठी दोन्ही बाजू तपासणे."""
    if df.empty or structure_info["structure"] == "INSUFFICIENT_DATA":
        return False, False
    last_close = df["close"].iloc[-1]
    broke_up = structure_info.get("last_swing_high") is not None and last_close > structure_info["last_swing_high"]
    broke_down = structure_info.get("last_swing_low") is not None and last_close < structure_info["last_swing_low"]
    return broke_up, broke_down


def compute_range_compression(df, lookback=20):
    """शेवटच्या N कँडल्समधील (उच्च−नीच) रेंज स्पॉट किंमतीच्या % मध्ये — Sideways किती 'घट्ट' आहे हे मोजण्यासाठी."""
    if df.empty or len(df) < 3:
        return None
    recent = df.tail(lookback)
    spot = recent["close"].iloc[-1]
    if spot <= 0:
        return None
    range_pct = (recent["high"].max() - recent["low"].min()) / spot * 100
    return round(range_pct, 3)


def classify_sideways(df_15m, structure_15m, rsi_check, india_vix, vix_max_threshold,
                       tight_range_pct=0.6, max_range_pct=1.5, rsi_low=40, rsi_high=60):
    """
    मार्केट खरोखरच Sideways (range-bound) आहे का हे ५ अटींनी तपासणे, आणि तसे असल्यास
    Iron Butterfly (खूप घट्ट रेंज) की Iron Condor (सैलसर रेंज) योग्य ते ठरवणे.
    """
    broke_up, broke_down = detect_any_break(df_15m, structure_15m)
    range_pct = compute_range_compression(df_15m)
    rsi_val = rsi_check.get("rsi")

    structure_ok = structure_15m["structure"] == "MIXED/RANGING"
    rsi_ok = (rsi_val is not None) and (rsi_low <= rsi_val <= rsi_high)
    no_break = (not broke_up) and (not broke_down)
    range_ok = (range_pct is not None) and (range_pct <= max_range_pct)
    vix_ok = (india_vix is not None) and (india_vix <= vix_max_threshold)

    is_sideways = structure_ok and rsi_ok and no_break and range_ok and vix_ok

    if not is_sideways:
        strategy_type = None
    elif range_pct is not None and range_pct <= tight_range_pct:
        strategy_type = "IRON_BUTTERFLY"
    else:
        strategy_type = "IRON_CONDOR"

    return {
        "is_sideways": is_sideways, "strategy_type": strategy_type, "range_pct": range_pct,
        "structure_ok": structure_ok, "rsi_ok": rsi_ok, "no_break": no_break,
        "range_ok": range_ok, "vix_ok": vix_ok,
    }


def _pop_lookup(raw_chain, side, strike):
    """दिलेल्या strike + side (call/put) साठी option_greeks मधून LTP व PoP मिळवणे."""
    for item in raw_chain:
        if item.get("strike_price") == strike:
            opt = item.get(side, {}) or {}
            greeks = opt.get("option_greeks", {}) or {}
            ltp = (opt.get("market_data", {}) or {}).get("ltp")
            return {
                "strike": strike, "instrument_key": opt.get("instrument_key"),
                "pop": greeks.get("pop"), "ltp": ltp,
            }
    return None


def select_iron_condor(raw_chain, atm_strike, step, hedge_width_points, pop_threshold_pct, max_widen_steps=12):
    """
    ATM पासून दोन्ही बाजूंनी (call व put) समांतर बाहेर सरकत, combined PoP threshold गाठेपर्यंत short strikes शोधणे.
    combined PoP ≈ short_call_pop + short_put_pop − 1 (approximation, exact नाही).
    """
    strikes_available = sorted({item.get("strike_price") for item in raw_chain if item.get("strike_price") is not None})
    if not strikes_available:
        return None

    for n in range(1, max_widen_steps + 1):
        short_call_strike = atm_strike + n * step
        short_put_strike = atm_strike - n * step
        if short_call_strike not in strikes_available or short_put_strike not in strikes_available:
            continue

        short_call = _pop_lookup(raw_chain, "call_options", short_call_strike)
        short_put = _pop_lookup(raw_chain, "put_options", short_put_strike)
        if not short_call or not short_put or short_call["pop"] is None or short_put["pop"] is None:
            continue
        if short_call["ltp"] is None or short_put["ltp"] is None:
            continue

        combined_pop = max(0.0, short_call["pop"] + short_put["pop"] - 1) * 100
        if combined_pop < pop_threshold_pct:
            continue

        long_call_strike = short_call_strike + hedge_width_points
        long_put_strike = short_put_strike - hedge_width_points
        if long_call_strike not in strikes_available or long_put_strike not in strikes_available:
            continue
        long_call = _pop_lookup(raw_chain, "call_options", long_call_strike)
        long_put = _pop_lookup(raw_chain, "put_options", long_put_strike)
        if not long_call or not long_put or long_call["ltp"] is None or long_put["ltp"] is None:
            continue

        net_credit = (short_call["ltp"] - long_call["ltp"]) + (short_put["ltp"] - long_put["ltp"])
        call_side_width = long_call_strike - short_call_strike
        put_side_width = short_put_strike - long_put_strike
        max_loss = max(call_side_width, put_side_width) - net_credit
        if net_credit <= 0 or max_loss <= 0:
            continue

        return {
            "strategy": "IRON_CONDOR",
            "legs": [
                {"role": "long_call_wing", "strike": long_call_strike, "instrument_key": long_call["instrument_key"], "transaction_type": "BUY", "ltp": long_call["ltp"]},
                {"role": "long_put_wing", "strike": long_put_strike, "instrument_key": long_put["instrument_key"], "transaction_type": "BUY", "ltp": long_put["ltp"]},
                {"role": "short_call", "strike": short_call_strike, "instrument_key": short_call["instrument_key"], "transaction_type": "SELL", "ltp": short_call["ltp"]},
                {"role": "short_put", "strike": short_put_strike, "instrument_key": short_put["instrument_key"], "transaction_type": "SELL", "ltp": short_put["ltp"]},
            ],
            "net_credit": round(net_credit, 2),
            "max_profit": round(net_credit, 2),
            "max_loss": round(max_loss, 2),
            "combined_pop_pct": round(combined_pop, 1),
        }
    return None


def select_iron_butterfly(raw_chain, atm_strike, hedge_width_points, pop_threshold_pct):
    """
    दोन्ही short legs ATM वर (call व put), wings ATM ± hedge_width_points वर.
    combined PoP इथे wing (long) legs च्या pop वरून अंदाजित — 'किंमत wings च्या आत राहण्याची शक्यता' साठी एक proxy (approximation).
    """
    short_call = _pop_lookup(raw_chain, "call_options", atm_strike)
    short_put = _pop_lookup(raw_chain, "put_options", atm_strike)
    long_call_strike = atm_strike + hedge_width_points
    long_put_strike = atm_strike - hedge_width_points
    long_call = _pop_lookup(raw_chain, "call_options", long_call_strike)
    long_put = _pop_lookup(raw_chain, "put_options", long_put_strike)

    if not all([short_call, short_put, long_call, long_put]):
        return None
    if any(x["ltp"] is None for x in [short_call, short_put, long_call, long_put]):
        return None
    if long_call["pop"] is None or long_put["pop"] is None:
        return None

    combined_pop = max(0.0, long_call["pop"] + long_put["pop"] - 1) * 100
    if combined_pop < pop_threshold_pct:
        return None

    net_credit = (short_call["ltp"] - long_call["ltp"]) + (short_put["ltp"] - long_put["ltp"])
    max_loss = hedge_width_points - net_credit
    if net_credit <= 0 or max_loss <= 0:
        return None

    return {
        "strategy": "IRON_BUTTERFLY",
        "legs": [
            {"role": "long_call_wing", "strike": long_call_strike, "instrument_key": long_call["instrument_key"], "transaction_type": "BUY", "ltp": long_call["ltp"]},
            {"role": "long_put_wing", "strike": long_put_strike, "instrument_key": long_put["instrument_key"], "transaction_type": "BUY", "ltp": long_put["ltp"]},
            {"role": "short_call_atm", "strike": atm_strike, "instrument_key": short_call["instrument_key"], "transaction_type": "SELL", "ltp": short_call["ltp"]},
            {"role": "short_put_atm", "strike": atm_strike, "instrument_key": short_put["instrument_key"], "transaction_type": "SELL", "ltp": short_put["ltp"]},
        ],
        "net_credit": round(net_credit, 2),
        "max_profit": round(net_credit, 2),
        "max_loss": round(max_loss, 2),
        "combined_pop_pct": round(combined_pop, 1),
    }

def detect_pullback_retest(df, broken_level, direction, tolerance_pct=0.3, lookback=10):
    """ब्रेकनंतर पुलबॅक व त्या लेव्हलचा रीटेस्ट झाला का ते तपासणे."""
    if broken_level is None or df.empty:
        return False, False
    recent = df.tail(lookback)
    tol = broken_level * (tolerance_pct / 100)
    if direction == "BULLISH":
        pulled_back = recent["low"].min() <= broken_level + tol
    else:
        pulled_back = recent["high"].max() >= broken_level - tol
    retested = abs(df["close"].iloc[-1] - broken_level) <= tol * 2
    return bool(pulled_back), bool(retested)


def limit_to_last_n_trading_days(df, n_days=100):
    """डेटाला शेवटच्या n_days ट्रेडिंग दिवसांपुरतं मर्यादित करणे — कॅलेंडर दिवस नाही, फक्त बाजार उघडलेले दिवस मोजून."""
    if df.empty:
        return df
    unique_dates = sorted(df["timestamp"].dt.date.unique())
    if len(unique_dates) <= n_days:
        return df
    cutoff_date = unique_dates[-n_days]
    return df[df["timestamp"].dt.date >= cutoff_date].reset_index(drop=True)


def run_signal_backtest(df, structure_order=3, forward_bars=5, min_move_pct=0.1, min_lookback=30, max_bars=None):
    """
    ऐतिहासिक इंडेक्स किंमत डेटावर walk-forward पद्धतीने (कोणतीही भविष्यातील माहिती न वापरता — no lookahead)
    Market Structure + Break + Pullback/Retest लॉजिक चालवून, प्रत्येक सिग्नलनंतर पुढच्या forward_bars
    बार्समध्ये किंमत खरंच अपेक्षित दिशेने सरकली का ते तपासणे.

    महत्त्वाची मर्यादा (हे स्पष्टपणे लक्षात ठेवा): हे फक्त दिशेच्या (directional) सिग्नलची अचूकता तपासतं —
    प्रत्यक्ष credit spread च्या पैशांचा backtest नाही, कारण जुन्या (expired) तारखांचा actual option
    premium डेटा Upstox कडून मिळत नाही (फक्त सध्याच्या/चालू expiry चा option chain उपलब्ध आहे).
    """
    if df.empty or len(df) < min_lookback + forward_bars + 1:
        return {"total": 0, "signals": []}

    n = len(df)
    end_idx = n - forward_bars
    start_idx = min_lookback
    if max_bars is not None and (end_idx - start_idx) > max_bars:
        start_idx = end_idx - max_bars  # फार मोठा डेटासेट असेल तर अलीकडच्या max_bars पुरतंच मर्यादित ठेवणे

    signals = []
    for i in range(start_idx, end_idx):
        window = df.iloc[:i + 1]  # फक्त आत्तापर्यंतचाच डेटा — lookahead टाळण्यासाठी हे अत्यावश्यक
        structure = classify_market_structure(window, order=structure_order)
        if structure["structure"] == "INSUFFICIENT_DATA":
            continue

        if structure["structure"].startswith("HH/HL"):
            direction = "BULLISH"
        elif structure["structure"].startswith("LH/LL"):
            direction = "BEARISH"
        else:
            continue  # RANGING मध्ये directional सिग्नल घेतला जात नाही

        broke, broken_level = detect_break(window, structure, direction)
        if not broke:
            continue
        pulled_back, retested = detect_pullback_retest(window, broken_level, direction)
        if not (pulled_back and retested):
            continue

        entry_price = float(window["close"].iloc[-1])
        entry_time = window["timestamp"].iloc[-1]
        future_price = float(df["close"].iloc[i + forward_bars])
        move_pct = round((future_price - entry_price) / entry_price * 100, 3)
        correct = (move_pct >= min_move_pct) if direction == "BULLISH" else (move_pct <= -min_move_pct)

        signals.append({
            "entry_time": entry_time, "direction": direction, "entry_price": round(entry_price, 2),
            "exit_price": round(future_price, 2), "move_pct": move_pct, "correct": bool(correct),
        })

    if not signals:
        return {"total": 0, "signals": []}

    sig_df = pd.DataFrame(signals)
    wins = sig_df[sig_df["correct"]]
    losses = sig_df[~sig_df["correct"]]

    return {
        "total": len(sig_df),
        "signals": signals,
        "win_rate": round(len(wins) / len(sig_df) * 100, 1),
        "avg_move_pct": round(sig_df["move_pct"].mean(), 3),
        "avg_win_move_pct": round(wins["move_pct"].mean(), 3) if not wins.empty else None,
        "avg_loss_move_pct": round(losses["move_pct"].mean(), 3) if not losses.empty else None,
        "bullish_count": int((sig_df["direction"] == "BULLISH").sum()),
        "bearish_count": int((sig_df["direction"] == "BEARISH").sum()),
    }


def run_signal_backtest_rr(df, structure_order=3, sl_pct=0.5, rr_ratio=2.0, min_lookback=30, max_bars=None, max_hold_bars=50):
    """
    Risk:Reward आधारित walk-forward backtest (no lookahead) — प्रत्येक सिग्नलनंतर, दिलेल्या SL% (एंट्री
    किमतीपासूनचं अंतर) व Risk:Reward गुणोत्तरावरून Target ठरवून, पुढे बार-बार-बार चालत जाऊन आधी काय
    touch होतं — SL आधी लागला (तोटा) की Target आधी लागला (नफा) — हे तपासणे. max_hold_bars च्या आत
    काहीच न लागल्यास 'OPEN' गणलं जातं. एकाच बारमध्ये दोन्ही touch झाल्यास पुराणमतवादी गृहीतक: SL आधी लागला असं मानणे
    (OHLC वरून intra-bar क्रम कळत नाही, त्यामुळे सुरक्षित बाजूने गृहीत धरणे).
    """
    if df.empty or len(df) < min_lookback + 2:
        return {"total": 0, "signals": []}

    n = len(df)
    end_idx = n - 1
    start_idx = min_lookback
    if max_bars is not None and (end_idx - start_idx) > max_bars:
        start_idx = end_idx - max_bars

    signals = []
    for i in range(start_idx, end_idx):
        window = df.iloc[:i + 1]
        structure = classify_market_structure(window, order=structure_order)
        if structure["structure"] == "INSUFFICIENT_DATA":
            continue

        if structure["structure"].startswith("HH/HL"):
            direction = "BULLISH"
        elif structure["structure"].startswith("LH/LL"):
            direction = "BEARISH"
        else:
            continue

        broke, broken_level = detect_break(window, structure, direction)
        if not broke:
            continue
        pulled_back, retested = detect_pullback_retest(window, broken_level, direction)
        if not (pulled_back and retested):
            continue

        entry_price = float(window["close"].iloc[-1])
        entry_time = window["timestamp"].iloc[-1]
        if direction == "BULLISH":
            sl_price = entry_price * (1 - sl_pct / 100)
            risk = entry_price - sl_price
            target_price = entry_price + risk * rr_ratio
        else:
            sl_price = entry_price * (1 + sl_pct / 100)
            risk = sl_price - entry_price
            target_price = entry_price - risk * rr_ratio

        outcome = "OPEN"
        exit_price = None
        exit_bars = None
        hold_end = min(i + 1 + max_hold_bars, n)
        for j in range(i + 1, hold_end):
            bar_high = df["high"].iloc[j]
            bar_low = df["low"].iloc[j]
            if direction == "BULLISH":
                hit_target = bar_high >= target_price
                hit_sl = bar_low <= sl_price
            else:
                hit_target = bar_low <= target_price
                hit_sl = bar_high >= sl_price
            if hit_sl:
                outcome, exit_price, exit_bars = "SL", sl_price, j - i
                break
            elif hit_target:
                outcome, exit_price, exit_bars = "TARGET", target_price, j - i
                break

        signals.append({
            "entry_time": entry_time, "direction": direction, "entry_price": round(entry_price, 2),
            "sl_price": round(sl_price, 2), "target_price": round(target_price, 2),
            "outcome": outcome, "exit_price": round(exit_price, 2) if exit_price else None, "bars_to_exit": exit_bars,
        })

    if not signals:
        return {"total": 0, "signals": []}

    sig_df = pd.DataFrame(signals)
    targets = sig_df[sig_df["outcome"] == "TARGET"]
    sls = sig_df[sig_df["outcome"] == "SL"]
    opens = sig_df[sig_df["outcome"] == "OPEN"]
    decided = len(targets) + len(sls)
    return {
        "total": len(sig_df), "signals": signals,
        "target_count": len(targets), "sl_count": len(sls), "open_count": len(opens),
        "win_rate": round(len(targets) / decided * 100, 1) if decided > 0 else None,
        "bullish_count": int((sig_df["direction"] == "BULLISH").sum()),
        "bearish_count": int((sig_df["direction"] == "BEARISH").sum()),
    }


def rsi_momentum_and_divergence(df, rsi_series, direction):
    """RSI मोमेंटम दिशेशी जुळते का, आणि साधी (simplified) डायव्हर्जन्स तपासणे."""
    if rsi_series is None or len(rsi_series) < 5 or df.empty:
        return {"momentum_ok": False, "divergence": "NONE", "rsi": None}
    last_rsi = float(rsi_series.iloc[-1])
    momentum_ok = (last_rsi > 50) if direction == "BULLISH" else (last_rsi < 50)

    recent_price = df["close"].tail(20)
    recent_rsi = rsi_series.tail(20)
    divergence = "NONE"
    if len(recent_price) >= 2:
        price_trend = recent_price.iloc[-1] - recent_price.iloc[0]
        rsi_trend = recent_rsi.iloc[-1] - recent_rsi.iloc[0]
        if direction == "BULLISH" and price_trend < 0 and rsi_trend > 0:
            divergence = "BULLISH_DIVERGENCE"
        elif direction == "BEARISH" and price_trend > 0 and rsi_trend < 0:
            divergence = "BEARISH_DIVERGENCE"

    return {"momentum_ok": momentum_ok, "divergence": divergence, "rsi": last_rsi}


def confirm_5m(df_5m, direction):
    """5-मिनिट कँडल दिशेच्या बाजूने बंद झाली का (अंतिम पुष्टीकरण)."""
    if df_5m.empty:
        return False
    last = df_5m.iloc[-1]
    return (last["close"] > last["open"]) if direction == "BULLISH" else (last["close"] < last["open"])


def supply_demand_zone(structure_info, direction):
    """साधा सप्लाय/डिमांड झोन (शेवटच्या स्विंग लेव्हलभोवती छोटा बफर)."""
    if direction == "BULLISH" and structure_info.get("last_swing_low"):
        low = structure_info["last_swing_low"]
        return (round(low * 0.998, 2), round(low * 1.002, 2))
    elif direction == "BEARISH" and structure_info.get("last_swing_high"):
        high = structure_info["last_swing_high"]
        return (round(high * 0.998, 2), round(high * 1.002, 2))
    return None


def fetch_market_news(max_items_per_feed=5):
    """
    राष्ट्रीय (भारत) व आंतरराष्ट्रीय मार्केट/बिझनेस न्यूज RSS फीड्समधून मिळवणे.
    कोणताही API key लागत नाही. एखादा फीड अयशस्वी झाला तरी बाकीचे दाखवले जातात (graceful degradation).
    """
    feeds = [
        {"name": "Economic Times Markets (भारत)", "url": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms"},
        {"name": "BBC Business (आंतरराष्ट्रीय)", "url": "https://feeds.bbci.co.uk/news/business/rss.xml"},
    ]
    results = []
    for feed in feeds:
        try:
            res = requests.get(feed["url"], timeout=6, headers={"User-Agent": "Mozilla/5.0"})
            if res.status_code != 200:
                continue
            root = ET.fromstring(res.content)
            headlines = []
            for item in root.findall(".//item")[:max_items_per_feed]:
                title_el = item.find("title")
                pubdate_el = item.find("pubDate")
                title = title_el.text.strip() if title_el is not None and title_el.text else None
                pubdate = pubdate_el.text.strip() if pubdate_el is not None and pubdate_el.text else ""
                if title:
                    headlines.append({"title": title, "pubdate": pubdate})
            if headlines:
                results.append({"source": feed["name"], "headlines": headlines})
        except Exception:
            continue  # हा फीड अयशस्वी — पुढच्या फीडकडे जाणे, संपूर्ण रिपोर्ट थांबवायचे नाही
    return results


def fetch_india_vix(access_token):
    """India VIX (instrument key: NSE_INDEX|India VIX) चा सध्याचा LTP मिळवणे."""
    try:
        headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
        key = urllib.parse.quote("NSE_INDEX|India VIX", safe="")
        url = f"https://api.upstox.com/v3/market-quote/ltp?instrument_key={key}"
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            data = res.json().get("data", {})
            for v in data.values():
                if "last_price" in v:
                    return float(v["last_price"])
        return None
    except Exception:
        return None


def get_available_margin(access_token):
    """Equity segment मधील उपलब्ध ट्रेडिंग मार्जिन (v2 Get Funds and Margin API)."""
    try:
        headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
        url = "https://api.upstox.com/v2/user/get-funds-and-margin?segment=SEC"
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            eq = res.json().get("data", {}).get("equity", {})
            return float(eq.get("available_margin", 0))
        return None
    except Exception:
        return None


def fetch_ltp_map(access_token, instrument_keys):
    """दिलेल्या instrument keys ची सद्य LTP्स एका डिक्शनरीमध्ये (v3 LTP API)."""
    if not instrument_keys:
        return {}
    try:
        headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
        keys_param = urllib.parse.quote(",".join(instrument_keys), safe=",|")
        url = f"https://api.upstox.com/v3/market-quote/ltp?instrument_key={keys_param}"
        res = requests.get(url, headers=headers, timeout=8)
        result = {}
        if res.status_code == 200:
            data = res.json().get("data", {})
            for v in data.values():
                tok = v.get("instrument_token")
                if tok:
                    result[tok] = float(v.get("last_price", 0))
        return result
    except Exception:
        return {}


def select_credit_spread(raw_chain, direction, hedge_width_points, pop_threshold_pct):
    """
    Upstox च्या option_greeks.pop (Probability of Profit, आधीच API मध्ये उपलब्ध) वापरून
    क्रेडिट स्प्रेड निवडणे:
    BULLISH -> Bull Put Spread (जवळचा OTM Put विकणे + आणखी दूरचा Put विकत घेणे - हेज)
    BEARISH -> Bear Call Spread (जवळचा OTM Call विकणे + आणखी दूरचा Call विकत घेणे - हेज)
    """
    if direction not in ("BULLISH", "BEARISH"):
        return None
    side = "put_options" if direction == "BULLISH" else "call_options"

    candidates = []
    for item in raw_chain:
        opt = item.get(side, {}) or {}
        greeks = opt.get("option_greeks", {}) or {}
        pop = greeks.get("pop")
        ltp = (opt.get("market_data", {}) or {}).get("ltp")
        instrument_key = opt.get("instrument_key")
        strike = item.get("strike_price")
        if pop is None or ltp is None or not instrument_key or strike is None or ltp <= 0:
            continue
        candidates.append({"strike": strike, "instrument_key": instrument_key, "pop": pop, "ltp": ltp})

    if not candidates:
        return None

    # शॉर्ट लेग: स्पॉटच्या सर्वात जवळच्या strike पासून सुरुवात करून, PoP >= threshold मिळेपर्यंत बाहेर जाणे
    if direction == "BULLISH":
        candidates_sorted = sorted(candidates, key=lambda c: -c["strike"])   # जवळपासून (उंच strike) खाली
    else:
        candidates_sorted = sorted(candidates, key=lambda c: c["strike"])    # जवळपासून (कमी strike) वर

    short_leg = next((c for c in candidates_sorted if c["pop"] * 100 >= pop_threshold_pct), None)
    if short_leg is None:
        return None

    # लाँग लेग (हेज): hedge_width_points इतकी आणखी दूर
    if direction == "BULLISH":
        target = short_leg["strike"] - hedge_width_points
        pool = [c for c in candidates if c["strike"] <= target]
        long_leg = max(pool, key=lambda c: c["strike"]) if pool else None
    else:
        target = short_leg["strike"] + hedge_width_points
        pool = [c for c in candidates if c["strike"] >= target]
        long_leg = min(pool, key=lambda c: c["strike"]) if pool else None

    if long_leg is None:
        return None

    net_credit = short_leg["ltp"] - long_leg["ltp"]
    spread_width = abs(short_leg["strike"] - long_leg["strike"])
    max_profit = net_credit
    max_loss = spread_width - net_credit

    if net_credit <= 0 or max_loss <= 0:
        return None

    return {
        "strategy": "BULL_PUT_SPREAD" if direction == "BULLISH" else "BEAR_CALL_SPREAD",
        "short_leg": short_leg,
        "long_leg": long_leg,
        "net_credit": round(net_credit, 2),
        "spread_width": spread_width,
        "max_profit": round(max_profit, 2),
        "max_loss": round(max_loss, 2),
        "short_pop_pct": round(short_leg["pop"] * 100, 1),
    }


def compute_position_size(available_margin, risk_pct, max_loss_per_unit, lot_size):
    """उपलब्ध मार्जिन × रिस्क% वरून लॉट्सची संख्या ठरवणे."""
    if not available_margin or max_loss_per_unit <= 0 or lot_size <= 0:
        return 0, 0.0
    risk_amount = available_margin * (risk_pct / 100.0)
    max_loss_per_lot = max_loss_per_unit * lot_size
    lots = int(risk_amount // max_loss_per_lot) if max_loss_per_lot > 0 else 0
    return lots, risk_amount


def get_static_ip_proxy_url():
    """
    Streamlit secrets मधून Static IP Proxy URL वाचणे (उदा. QuotaGuard Static, Fixie, इ.).
    .streamlit/secrets.toml मध्ये असं ठेवा:
        [proxy]
        url = "http://username:password@static.quotaguard.com:9293"
    Upstox च्या Static IP नियमामुळे फक्त ऑर्डर-प्लेसमेंट कॉल्ससाठीच हा प्रॉक्सी वापरला जातो —
    funds/candles/option chain सारख्या इतर API ना Static IP लागत नाही.
    """
    try:
        return st.secrets.get("proxy", {}).get("url", "").strip() or None
    except Exception:
        return None


def check_proxy_egress_ip(proxy_url, timeout=8):
    """प्रॉक्सीमधून सध्या कोणता public IP बाहेर पडतोय ते तपासणे (सेटअप डीबग करण्यासाठी)."""
    try:
        proxies = {"http": proxy_url, "https": proxy_url}
        res = requests.get("https://api.ipify.org?format=json", proxies=proxies, timeout=timeout)
        if res.status_code == 200:
            return res.json().get("ip")
        return None
    except Exception:
        return None


def get_registered_static_ips(access_token):
    """Upstox कडे सध्या नोंदवलेले Static IPs (primary/secondary) मिळवणे."""
    try:
        headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
        res = requests.get("https://api.upstox.com/v2/user/ip", headers=headers, timeout=8)
        if res.status_code == 200:
            return res.json().get("data", {})
        return None
    except Exception:
        return None


def check_database_health():
    """सर्व अपेक्षित DB tables अस्तित्वात आहेत का व त्यांच्यात किती रांगा आहेत ते तपासणे."""
    expected_tables = ["historical_candles", "oi_diff_snapshots", "live_trades", "order_log"]
    result = {}
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        existing_tables = {row[0] for row in cur.fetchall()}
        for t in expected_tables:
            if t in existing_tables:
                cur.execute(f"SELECT COUNT(*) FROM {t}")
                result[t] = {"exists": True, "rows": cur.fetchone()[0]}
            else:
                result[t] = {"exists": False, "rows": 0}
        conn.close()
        return {"status": "ok", "tables": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def check_pdf_dependencies():
    """PDF रिपोर्टसाठी लागणारी kaleido व reportlab पॅकेजेस उपलब्ध आहेत का तपासणे."""
    result = {}
    try:
        import kaleido  # noqa: F401
        result["kaleido"] = True
    except ImportError:
        result["kaleido"] = False
    try:
        import reportlab  # noqa: F401
        result["reportlab"] = True
    except ImportError:
        result["reportlab"] = False
    _font_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    result["fonts_present"] = os.path.exists(os.path.join(_font_dir, "DejaVuSans.ttf"))
    return result


def get_data_freshness(symbol):
    """शेवटचा OI snapshot किती वेळापूर्वीचा आहे ते तपासणे — जुना असेल तर काहीतरी थांबलंय असा इशारा."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "SELECT trade_date, snapshot_time FROM oi_diff_snapshots WHERE symbol=? ORDER BY trade_date DESC, snapshot_time DESC LIMIT 1",
            (symbol,),
        )
        row = cur.fetchone()
        conn.close()
        if not row:
            return {"has_data": False}
        trade_date, snapshot_time = row
        last_dt = datetime.datetime.strptime(f"{trade_date} {snapshot_time}", "%Y-%m-%d %H:%M")
        now_ist = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
        minutes_ago = (now_ist - last_dt).total_seconds() / 60
        return {"has_data": True, "last_snapshot": f"{trade_date} {snapshot_time}", "minutes_ago": round(minutes_ago, 1)}
    except Exception as e:
        return {"has_data": False, "error": str(e)}


def run_system_diagnostics(access_token, symbol):
    """वरील सर्व तपासण्या एकत्र चालवून एक संपूर्ण ✅/❌ रिपोर्ट तयार करणे — रोज ट्रेडिंग सुरू करण्याआधी वापरण्यासाठी."""
    diagnostics = {"checked_at": (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).strftime("%Y-%m-%d %H:%M:%S IST")}

    # १. Token Validity — आधीच verified असलेला funds endpoint वापरणे (नवीन endpoint गृहीत धरण्याऐवजी)
    margin = get_available_margin(access_token)
    diagnostics["token_valid"] = margin is not None

    # २. Static IP Proxy
    proxy_url = get_static_ip_proxy_url()
    diagnostics["proxy_configured"] = proxy_url is not None
    if proxy_url:
        egress_ip = check_proxy_egress_ip(proxy_url)
        registered = get_registered_static_ips(access_token)
        diagnostics["proxy_ip_match"] = (
            egress_ip is not None and registered is not None
            and egress_ip in {registered.get("primary_ip"), registered.get("secondary_ip")}
        )
    else:
        diagnostics["proxy_ip_match"] = None  # लागू नाही

    # ३. Database Health
    diagnostics["db_health"] = check_database_health()

    # ४. PDF Dependencies
    diagnostics["pdf_deps"] = check_pdf_dependencies()

    # ५. Data Freshness
    diagnostics["data_freshness"] = get_data_freshness(symbol)

    return diagnostics


def fetch_broker_positions(access_token):
    """Upstox कडून सद्य (आजच्या) पोझिशन्स आणणे — Portfolio API सुद्धा काही केसेसमध्ये Static IP मागू शकतो,
    त्यामुळे इथेही (उपलब्ध असल्यास) तोच Static IP Proxy वापरला जातो."""
    try:
        headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
        proxy_url = get_static_ip_proxy_url()
        proxies = {"http": proxy_url, "https": proxy_url} if proxy_url else None
        res = requests.get(
            "https://api.upstox.com/v2/portfolio/short-term-positions",
            headers=headers, timeout=10, proxies=proxies,
        )
        if res.status_code == 200:
            return res.json().get("data", [])
        return None
    except Exception:
        return None


def reconcile_positions(access_token, symbol):
    """
    स्थानिक DB मधील OPEN (LIVE) ट्रेड्सची तुलना Upstox कडील खऱ्या पोझिशन्सशी करून विसंगती शोधणे —
    उदा. तुम्ही Upstox app मधून manually एखादी पोझिशन बंद केली, तर हा सिस्टीम अजूनही 'OPEN' समजत राहील,
    चुकीचा MTM व circuit breaker मोजत राहील. फक्त LIVE ट्रेड्ससाठी लागू (PAPER ट्रेड्स प्रत्यक्ष ब्रोकरकडे नसतातच).
    """
    broker_positions = fetch_broker_positions(access_token)
    if broker_positions is None:
        return {"status": "error", "message": "Broker positions मिळाल्या नाहीत (API त्रुटी किंवा Static IP आवश्यक असू शकतो)."}

    broker_qty_map = {}
    for pos in broker_positions:
        key = pos.get("instrument_token")
        qty = pos.get("quantity", 0)
        if key:
            broker_qty_map[key] = broker_qty_map.get(key, 0) + qty

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT trade_id, legs_json, strikes_summary FROM live_trades WHERE symbol=? AND status='OPEN' AND COALESCE(mode,'LIVE')='LIVE'",
        (symbol,),
    )
    local_open = cur.fetchall()
    conn.close()

    mismatches = []
    local_keys = set()
    for trade_id, legs_json_str, strikes_summary in local_open:
        legs = json.loads(legs_json_str) if legs_json_str else []
        for leg in legs:
            key = leg.get("instrument_key")
            local_keys.add(key)
            broker_qty = broker_qty_map.get(key, 0)
            if broker_qty == 0:
                mismatches.append({
                    "trade_id": trade_id, "strikes_summary": strikes_summary, "leg_role": leg.get("role"),
                    "instrument_key": key,
                })

    # उलट दिशा — Broker कडे उघडी पोझिशन आहे, पण त्या instrument_key शी संबंधित कोणताही स्थानिक OPEN trade नाही.
    # (instrument_token हा अनेकदा अपारदर्शक अंकी key असतो, त्यामुळे हे symbol-निहाय फिल्टर करता येत नाही —
    # खाली दिसणाऱ्या सर्व नोंदी या app शी संबंधित नसतीलही, ते युजरने स्वतः पडताळावं.)
    unexplained_broker_positions = [
        {"instrument_key": key, "quantity": qty}
        for key, qty in broker_qty_map.items() if qty != 0 and key not in local_keys
    ]

    return {
        "status": "ok", "mismatches": mismatches, "unexplained_broker_positions": unexplained_broker_positions,
        "checked_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def get_db_backup_bytes():
    """सद्य DB फाईल bytes स्वरूपात परत करणे — डाऊनलोड बटणासाठी (Ephemeral Streamlit Cloud storage विरुद्ध संरक्षण)."""
    try:
        with open(DB_PATH, "rb") as f:
            return f.read()
    except Exception:
        return None


def restore_db_from_bytes(uploaded_bytes):
    """अपलोड केलेल्या backup वरून DB बदलणे — आधी सद्य DB चा स्वतःचा सुरक्षा-backup घेऊन मगच बदलणे."""
    try:
        if os.path.exists(DB_PATH):
            safety_backup_path = DB_PATH + ".before_restore.bak"
            with open(DB_PATH, "rb") as src, open(safety_backup_path, "wb") as dst:
                dst.write(src.read())
        with open(DB_PATH, "wb") as f:
            f.write(uploaded_bytes)
        return True, "Restore यशस्वी झाला."
    except Exception as e:
        return False, f"Restore अयशस्वी: {e}"


def execute_order_leg_set(access_token, orders, trading_mode):
    """
    सर्व ऑर्डर-प्लेसमेंट याच एका फंक्शनमधून जाते, जेणेकरून LIVE आणि PAPER मध्ये वर्तन (SL/Target,
    Circuit Breaker, Position Sizing सगळं) एकसारखंच राहील — फक्त ऑर्डर प्रत्यक्षात Upstox कडे
    जाते की नाही, इतकाच फरक असतो.

    trading_mode == "LIVE": खरा Upstox Multi Order API कॉल (Static IP Proxy मार्गे).
    trading_mode == "PAPER": कोणताही खरा API कॉल न करता, प्रत्येक leg ची सध्याची मार्केट LTP आणून
    त्यावरच तात्काळ भरलेली (filled) सिम्युलेटेड ऑर्डर तयार करणे — त्यामुळे किंमती खऱ्याच बाजारातल्या
    असतात, फक्त पैसे हलत नाहीत.
    """
    if trading_mode == "LIVE":
        return place_multi_leg_order(access_token, orders)

    instrument_keys = [o["instrument_token"] for o in orders]
    ltp_map = fetch_ltp_map(access_token, instrument_keys)
    if any(ltp_map.get(k) is None for k in instrument_keys):
        return None, {"status": "error", "errors": [{"message": "Paper fill साठी एका किंवा अधिक legs ची LTP मिळाली नाही."}]}

    batch_id = f"{int(time.time())}-{uuid.uuid4().hex[:6]}"
    order_ids = [f"PAPER-{batch_id}-{i}" for i in range(len(orders))]
    return 200, {"status": "success", "data": {"order_ids": order_ids}, "paper_fills": ltp_map}


def place_multi_leg_order(access_token, orders):
    """
    Upstox v2 Multi Order API — सर्व BUY (हेज) आधी, नंतर सर्व SELL एक्झिक्यूट होतात.
    Upstox च्या Static IP नियमामुळे (UDAPI1154) हा कॉल — Proxy कॉन्फिगर केलेला असल्यास — त्या
    Static IP Proxy मधूनच पाठवला जातो, कारण ऑर्डर-प्लेसमेंट API साठी नोंदणीकृत Static IP सक्तीचा आहे.
    """
    try:
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token.strip()}",
        }
        proxy_url = get_static_ip_proxy_url()
        proxies = {"http": proxy_url, "https": proxy_url} if proxy_url else None
        url = "https://api.upstox.com/v2/order/multi/place"
        res = requests.post(url, headers=headers, json=orders, timeout=15, proxies=proxies)
        try:
            body = res.json()
        except Exception:
            body = {"raw": res.text}
        return res.status_code, body
    except Exception as e:
        return None, {"error": str(e)}


def normalize_legs(strategy_result):
    """कोणत्याही स्ट्रॅटेजी रिझल्टला (2-leg स्प्रेड किंवा 4-leg कंडोर/बटरफ्लाय) समान legs-list स्वरूपात आणणे."""
    if "legs" in strategy_result:
        return strategy_result["legs"]
    return [
        {"role": "long_hedge", "strike": strategy_result["long_leg"]["strike"],
         "instrument_key": strategy_result["long_leg"]["instrument_key"], "transaction_type": "BUY"},
        {"role": "short_leg", "strike": strategy_result["short_leg"]["strike"],
         "instrument_key": strategy_result["short_leg"]["instrument_key"], "transaction_type": "SELL"},
    ]


def open_multi_leg_trade(access_token, symbol, strategy_result, lots, lot_size, sl_pct_of_max_loss, target_pct_of_max_profit, product_type, trading_mode="LIVE", trading_style="INTRADAY"):
    """कोणतीही स्ट्रॅटेजी (2-leg क्रेडिट स्प्रेड किंवा 4-leg Iron Condor/Butterfly) उघडणे (LIVE किंवा PAPER) व DB मध्ये नोंद करणे."""
    legs = normalize_legs(strategy_result)
    qty = lots * lot_size

    orders = [
        {
            "quantity": qty, "product": product_type, "validity": "DAY", "price": 0,
            "tag": f"A1_{leg['role'].upper()[:16]}", "instrument_token": leg["instrument_key"],
            "order_type": "MARKET", "transaction_type": leg["transaction_type"],
            "disclosed_quantity": 0, "trigger_price": 0, "is_amo": False,
        }
        for leg in legs
    ]
    status_code, resp = execute_order_leg_set(access_token, orders, trading_mode)
    if status_code != 200 or resp.get("status") != "success":
        return False, resp

    order_ids = resp.get("data", {}).get("order_ids", [])
    max_loss_total = strategy_result["max_loss"] * lot_size
    max_profit_total = strategy_result["max_profit"] * lot_size
    sl_pnl_level = -(max_loss_total * (sl_pct_of_max_loss / 100.0))
    target_pnl_level = max_profit_total * (target_pct_of_max_profit / 100.0)
    strikes_summary = " · ".join(f"{leg['role']}:{leg['strike']:.0f}" for leg in legs)

    trade_id = f"{'PAPER' if trading_mode == 'PAPER' else symbol}_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    log_orders_batch(order_ids, trade_id, symbol, trading_mode, orders, status="COMPLETE")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """INSERT OR IGNORE INTO live_trades
           (trade_id, trade_date, symbol, strategy, short_strike, long_strike, short_instrument, long_instrument,
            lots, lot_size, net_credit, max_profit, max_loss, sl_pnl_level, target_pnl_level,
            entry_time, exit_time, exit_reason, realized_pnl, status, short_order_id, long_order_id,
            legs_json, strikes_summary, mode, trading_style)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            trade_id, datetime.date.today().strftime("%Y-%m-%d"), symbol, strategy_result["strategy"],
            None, None, None, None,
            lots, lot_size, strategy_result["net_credit"], max_profit_total, max_loss_total,
            sl_pnl_level, target_pnl_level,
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), None, None, None, "OPEN",
            None, None,
            json.dumps(legs), strikes_summary, trading_mode, trading_style,
        ),
    )
    inserted = cur.rowcount > 0
    conn.commit()
    conn.close()
    if not inserted:
        # अत्यंत दुर्मिळ केस — uuid suffix असूनही trade_id टक्कर झाली (जवळजवळ अशक्य, तरीही शांतपणे न सोडता कळवणे)
        return False, {"status": "error", "message": f"Trade DB मध्ये नोंदवता आला नाही (trade_id टक्कर: {trade_id}). ऑर्डर प्रत्यक्षात प्लेस झाला असेल तर Reconciliation Check चालवून तपासा."}
    return True, {"trade_id": trade_id, "order_ids": order_ids}


def manage_open_trades(access_token, symbol, product_type, eod_squareoff_hour=15, eod_squareoff_minute=15, oi_reversal_exit_enabled=False):
    """
    उघड्या (OPEN) ट्रेड्सचे (कोणत्याही leg-संख्येचे) सद्य P&L तपासून SL / Target वर आपोआप बंद करणे.
    Intraday ट्रेड्ससाठी EOD Square-off (डीफॉल्ट 15:15 IST) आपोआप लागू होतो — ब्रोकरचा MIS
    ऑटो-स्क्वेअर-ऑफ जसा असतो तसाच, जेणेकरून Intraday पोझिशन रात्रभर उघडी राहणार नाही.
    oi_reversal_exit_enabled=True असल्यास, Directional स्प्रेड्स (Bull Put / Bear Call) साठी OI Diff
    Tracker चा सिग्नल पोझिशनच्या विरोधात सक्रियपणे फिरला तर SL/Target च्या आधीच लवकर एक्झिट होतो
    (Iron Condor/Butterfly सारख्या non-directional स्ट्रॅटेजींना हे लागू होत नाही).
    """
    ist_now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    past_eod_cutoff = (ist_now.hour, ist_now.minute) >= (eod_squareoff_hour, eod_squareoff_minute)
    oi_signal_latest = get_latest_oi_signal(symbol) if oi_reversal_exit_enabled else None

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """SELECT trade_id, legs_json, lots, lot_size, net_credit, sl_pnl_level, target_pnl_level, mode, trading_style, strategy
           FROM live_trades WHERE symbol=? AND status='OPEN'""",
        (symbol,),
    )
    open_trades = cur.fetchall()
    if not open_trades:
        conn.close()
        return []

    parsed_trades = []
    all_keys = set()
    for (trade_id, legs_json_str, lots, lot_size, net_credit, sl_level, target_level, trade_mode, trade_style, strategy_name) in open_trades:
        legs = json.loads(legs_json_str) if legs_json_str else []
        for leg in legs:
            all_keys.add(leg["instrument_key"])
        parsed_trades.append((trade_id, legs, lots, lot_size, net_credit, sl_level, target_level, trade_mode or "LIVE", trade_style or "INTRADAY", strategy_name or ""))

    ltp_map = fetch_ltp_map(access_token, list(all_keys))

    closed_summaries = []
    for (trade_id, legs, lots, lot_size, net_credit, sl_level, target_level, trade_mode, trade_style, strategy_name) in parsed_trades:
        if not legs:
            continue
        current_ltps = {leg["instrument_key"]: ltp_map.get(leg["instrument_key"]) for leg in legs}
        if any(v is None for v in current_ltps.values()):
            continue  # काही leg ची सद्य LTP मिळाली नाही — ही तपासणी पुढच्या रनला पुन्हा होईल

        # सामान्य सूत्र: मूळ SELL leg → +sign, मूळ BUY leg → -sign (entry credit आणि आताचा close-cost सुसंगत ठेवण्यासाठी)
        cost_to_close_now = sum(
            current_ltps[leg["instrument_key"]] * (1 if leg["transaction_type"] == "SELL" else -1)
            for leg in legs
        )
        current_pnl = (net_credit - cost_to_close_now) * lots * lot_size

        exit_reason = None
        if current_pnl <= sl_level:
            exit_reason = "SL"
        elif current_pnl >= target_level:
            exit_reason = "TARGET"
        elif trade_style == "INTRADAY" and past_eod_cutoff:
            exit_reason = "EOD_SQUAREOFF"
        elif oi_reversal_exit_enabled and trade_style == "INTRADAY" and oi_signal_latest:
            trade_direction = infer_direction_from_strategy(strategy_name)
            if trade_direction:
                ok, _ = check_oi_confirmation(trade_direction, oi_signal_latest, strictness="A")
                if not ok:
                    exit_reason = "OI_REVERSAL"

        if exit_reason:
            qty = lots * lot_size
            close_orders = [
                {
                    "quantity": qty, "product": product_type, "validity": "DAY", "price": 0,
                    "tag": f"A1_CLOSE_{leg['role'].upper()[:12]}", "instrument_token": leg["instrument_key"],
                    "order_type": "MARKET",
                    "transaction_type": ("SELL" if leg["transaction_type"] == "BUY" else "BUY"),
                    "disclosed_quantity": 0, "trigger_price": 0, "is_amo": False,
                }
                for leg in legs
            ]
            status_code, resp = execute_order_leg_set(access_token, close_orders, trade_mode)
            if status_code == 200 and resp.get("status") == "success":
                order_ids = resp.get("data", {}).get("order_ids", [])
                log_orders_batch(order_ids, trade_id, symbol, trade_mode, close_orders, status="COMPLETE")
                cur.execute(
                    """UPDATE live_trades SET status='CLOSED', exit_time=?, exit_reason=?, realized_pnl=?
                       WHERE trade_id=?""",
                    (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), exit_reason, round(current_pnl, 2), trade_id),
                )
                conn.commit()
                closed_summaries.append({"trade_id": trade_id, "reason": exit_reason, "pnl": round(current_pnl, 2), "mode": trade_mode})

    conn.close()
    return closed_summaries


def get_latest_oi_signal(symbol):
    """आजच्या दिवसातील Put-Call OI Diff Tracker चा सर्वात अलीकडचा सिग्नल मिळवणे (OI Confirmation Gate साठी)."""
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT signal FROM oi_diff_snapshots WHERE symbol=? AND trade_date=? ORDER BY snapshot_time DESC LIMIT 1",
        (symbol, today_str),
    )
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


def infer_direction_from_strategy(strategy_name):
    """स्ट्रॅटेजीच्या नावावरून तिची दिशा ठरवणे — Iron Condor/Butterfly साठी None (त्या non-directional असतात)."""
    if "BULL" in strategy_name:
        return "BULLISH"
    if "BEAR" in strategy_name:
        return "BEARISH"
    return None


def check_oi_confirmation(direction, oi_signal, strictness="A"):
    """
    Direction Engine च्या दिशेशी OI Diff Tracker सिग्नल जुळतो का तपासणे — Intraday एंट्रीसाठी अतिरिक्त गेट.
    Option A (Conflict Filter, डीफॉल्ट): फक्त सक्रिय विरोध (उलट दिशेचा OI सिग्नल) असेल तरच ब्लॉक —
    Weakening किंवा Neutral पास होतात (OI किंमतीच्या मागे असू शकतो, हे सामान्य आहे).
    Option B (Strict Confirmation): फक्त पूर्ण जुळणी (Weakening सुद्धा नाही) असेल तरच पास.
    OI डेटा उपलब्ध नसल्यास गेट वगळला जातो (ब्लॉक होत नाही).
    """
    if oi_signal is None:
        return True, "OI data unavailable — gate skipped"
    if direction == "BULLISH":
        ok = ("BEARISH" not in oi_signal) if strictness == "A" else (oi_signal == "🟢 BULLISH")
    elif direction == "BEARISH":
        ok = ("BULLISH" not in oi_signal) if strictness == "A" else (oi_signal == "🔴 BEARISH")
    else:
        ok = True
    return ok, oi_signal


# =========================================================
# Swing Trading साठी प्रोफेशनल OI Analysis: OI-Price Matrix, PCR Contrarian, Max Pain, Rollover
# (Intraday च्या 10-मिनिटांच्या snapshot गेटपेक्षा वेगळे — हे मल्टी-डे/मल्टी-एक्स्पायरी दृष्टीकोन वापरतात,
#  जेणेकरून रोजच्या आवाजाकडे दुर्लक्ष होऊन फक्त मोठ्या पोझिशनिंग कलाकडे लक्ष जाईल)
# =========================================================

def _extract_oi_ltp(item, side):
    """raw_chain मधील एका strike-item मधून दिलेल्या side (call_options/put_options) ची OI व LTP काढणे."""
    opt = item.get(side, {}) or {}
    mkt = opt.get("market_data", {}) or {}
    oi = mkt.get("oi")
    ltp = mkt.get("ltp")
    return (int(oi) if oi is not None else 0), (float(ltp) if ltp is not None else None)


def get_previous_day_total_oi(symbol):
    """आजच्या आधीच्या शेवटच्या ट्रेडिंग दिवसाचा शेवटचा एकूण (Call+Put) OI मिळवणे — oi_diff_snapshots मधून."""
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """SELECT total_call_oi, total_put_oi FROM oi_diff_snapshots
           WHERE symbol=? AND trade_date < ? ORDER BY trade_date DESC, snapshot_time DESC LIMIT 1""",
        (symbol, today_str),
    )
    row = cur.fetchone()
    conn.close()
    return (row[0] + row[1]) if row else None


def compute_oi_price_matrix(current_total_oi, prev_total_oi, current_price, prev_price):
    """
    Long Buildup / Short Buildup / Short Covering / Long Unwinding — किंमत आणि एकूण OI दोन्हीच्या
    दिशेवरून पोझिशनिंगचा खरा प्रकार ठरवणे. फक्त 'OI वाढला' इतकंच बघण्यापेक्षा जास्त माहितीपूर्ण —
    कारण OI वाढ नवीन पोझिशनमुळे (मजबूत) की जुनी बंद होण्यामुळे (तात्पुरती) हे वेगळं करतं.
    """
    if None in (current_total_oi, prev_total_oi, current_price, prev_price):
        return {"category": "INSUFFICIENT_DATA", "bias": "NEUTRAL", "strength": "-"}
    price_up = current_price > prev_price
    oi_up = current_total_oi > prev_total_oi
    if price_up and oi_up:
        return {"category": "LONG_BUILDUP", "bias": "BULLISH", "strength": "Strong"}
    if (not price_up) and oi_up:
        return {"category": "SHORT_BUILDUP", "bias": "BEARISH", "strength": "Strong"}
    if price_up and (not oi_up):
        return {"category": "SHORT_COVERING", "bias": "BULLISH", "strength": "Weak/Temporary"}
    return {"category": "LONG_UNWINDING", "bias": "BEARISH", "strength": "Weak/Temporary"}


def compute_pcr_signal(total_put_oi, total_call_oi, high_threshold=1.5, low_threshold=0.5):
    """
    PCR (Put-Call Ratio) कधीकधी Contrarian वाचला जातो: टोकाच्या पातळीवर उलट दिशेचा इशारा देतो —
    खूप जास्त PCR = भरपूर Puts विकले गेलेत = मजबूत सपोर्ट = अनेकदा उलट तेजीचा (bullish) संकेत.
    खूप कमी PCR = भरपूर Calls विकले गेलेत = मजबूत रेझिस्टन्स = अनेकदा उलट मंदीचा (bearish) संकेत.
    """
    if not total_call_oi:
        return None, "NEUTRAL"
    pcr = round(total_put_oi / total_call_oi, 2)
    if pcr >= high_threshold:
        return pcr, "BULLISH"
    if pcr <= low_threshold:
        return pcr, "BEARISH"
    return pcr, "NEUTRAL"


def compute_max_pain(raw_chain):
    """
    प्रत्येक संभाव्य expiry-settlement strike साठी Option Writers चं एकूण नुकसान काढून,
    सगळ्यात कमी नुकसान असलेला strike (Max Pain) शोधणे — theory नुसार किंमत expiry जवळ या
    strike कडे झुकते, कारण मोठे option writers ती तिकडे ढकलण्याचा प्रयत्न करतात असं मानलं जातं.
    """
    strikes_data = []
    for item in raw_chain:
        strike = item.get("strike_price")
        if strike is None:
            continue
        ce_oi, _ = _extract_oi_ltp(item, "call_options")
        pe_oi, _ = _extract_oi_ltp(item, "put_options")
        strikes_data.append({"strike": strike, "ce_oi": ce_oi, "pe_oi": pe_oi})

    if not strikes_data:
        return None

    candidate_strikes = sorted({d["strike"] for d in strikes_data})
    min_pain, max_pain_strike = None, None
    for settlement in candidate_strikes:
        total_pain = 0
        for d in strikes_data:
            k = d["strike"]
            if settlement > k:
                total_pain += (settlement - k) * d["ce_oi"]
            elif settlement < k:
                total_pain += (k - settlement) * d["pe_oi"]
        if min_pain is None or total_pain < min_pain:
            min_pain, max_pain_strike = total_pain, settlement
    return max_pain_strike


def fetch_next_expiry_option_chain(access_token, symbol):
    """
    दुसऱ्या (पुढच्या) expiry चा option chain मिळवणे — Rollover Analysis साठी.
    fetch_upstox_option_chain मध्ये आधीच वापरलेला, verified expiry-listing + chain-fetch पॅटर्नच पुन्हा वापरला आहे,
    फक्त expiries[0] ऐवजी expiries[1] निवडला जातो.
    """
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
    try:
        expiry_url = f"https://api.upstox.com/v2/option/contract?instrument_key={requests.utils.quote(instrument_key)}"
        exp_res = requests.get(expiry_url, headers=headers, timeout=8)
        if exp_res.status_code != 200:
            return None, None
        exp_data = exp_res.json().get("data", [])
        expiries = sorted({item.get("expiry") for item in exp_data if item.get("expiry")})
        if len(expiries) < 2:
            return None, None  # पुढची expiry उपलब्ध नाही (उदा. महिन्याची शेवटची expiry सिरीज)
        next_expiry = expiries[1]
        url = f"https://api.upstox.com/v2/option/chain?instrument_key={requests.utils.quote(instrument_key)}&expiry_date={next_expiry}"
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            data = res.json().get("data", [])
            if isinstance(data, dict):
                data = list(data.values())
            return data, next_expiry
        return None, None
    except Exception:
        return None, None


def compute_rollover_proxy(near_chain, next_chain, atm_strike):
    """
    खरा Futures Rollover % नाही (हे सिस्टीम Futures नाही तर फक्त Options डेटा वापरते) — पण दोन प्रॉक्सींवरून
    रोलओव्हर-सदृश कल काढणे:
    1. OI Distribution: पुढच्या expiry मध्ये आधीच किती OI जमा झालंय (एकूणच्या तुलनेत %)
    2. Cost-of-Carry: ATM वर Put-Call Parity ने काढलेली Synthetic Future किंमत — जवळची expiry वि पुढची expiry
       (पुढची expiry प्रीमियमवर ट्रेड होत असेल तर बाजाराचा कल तेजीकडे मानला जातो, आणि उलट)
    """
    def total_oi(chain):
        total = 0
        for item in chain:
            ce_oi, _ = _extract_oi_ltp(item, "call_options")
            pe_oi, _ = _extract_oi_ltp(item, "put_options")
            total += ce_oi + pe_oi
        return total

    def synthetic_future(chain, strike):
        for item in chain:
            if item.get("strike_price") == strike:
                _, ce_ltp = _extract_oi_ltp(item, "call_options")
                _, pe_ltp = _extract_oi_ltp(item, "put_options")
                if ce_ltp is not None and pe_ltp is not None:
                    return strike + ce_ltp - pe_ltp
        return None

    if not near_chain or not next_chain:
        return None

    near_total = total_oi(near_chain)
    next_total = total_oi(next_chain)
    rollover_pct = round((next_total / (near_total + next_total)) * 100, 1) if (near_total + next_total) > 0 else None

    near_synthetic = synthetic_future(near_chain, atm_strike)
    next_synthetic = synthetic_future(next_chain, atm_strike)
    cost_of_carry = round(next_synthetic - near_synthetic, 2) if (near_synthetic is not None and next_synthetic is not None) else None

    bias = "NEUTRAL"
    if cost_of_carry is not None:
        if cost_of_carry > 0:
            bias = "BULLISH"
        elif cost_of_carry < 0:
            bias = "BEARISH"

    return {
        "rollover_pct": rollover_pct, "cost_of_carry": cost_of_carry, "bias": bias,
        "near_expiry_total_oi": near_total, "next_expiry_total_oi": next_total,
    }


def swing_oi_gate(pipeline_direction, oi_price_matrix, pcr_bias, max_pain_strike, current_price, rollover_info, max_opposing=1):
    """
    Swing साठी OI-Price Matrix + PCR Contrarian + Max Pain + Rollover एकत्र करून एक गेट तयार करणे.
    तत्त्व Intraday च्या Option A (Conflict Filter) सारखंच — सक्रिय विरोधी सिग्नल्सची संख्या max_opposing
    पेक्षा जास्त असेल तरच ब्लॉक; कमजोर/तटस्थ सिग्नल्स ब्लॉक करत नाहीत.
    """
    signals = []
    if oi_price_matrix and oi_price_matrix["bias"] != "NEUTRAL":
        signals.append(("OI-Price Matrix", oi_price_matrix["bias"]))
    if pcr_bias and pcr_bias != "NEUTRAL":
        signals.append(("PCR Contrarian", pcr_bias))
    if max_pain_strike is not None and current_price:
        mp_bias = "BEARISH" if max_pain_strike < current_price else ("BULLISH" if max_pain_strike > current_price else "NEUTRAL")
        if mp_bias != "NEUTRAL":
            signals.append(("Max Pain", mp_bias))
    if rollover_info and rollover_info.get("bias") != "NEUTRAL":
        signals.append(("Rollover", rollover_info["bias"]))

    opposing = [s for s in signals if s[1] != pipeline_direction]
    supporting = [s for s in signals if s[1] == pipeline_direction]
    ok = len(opposing) <= max_opposing
    return ok, {"supporting": supporting, "opposing": opposing, "total_signals": len(signals)}


def get_todays_realized_pnl(symbol, trading_mode="LIVE"):
    """आजच्या दिवसात बंद झालेल्या (CLOSED) ट्रेड्सचा एकूण वास्तविक नफा/तोटा (डेली सर्किट ब्रेकरसाठी).
    PAPER आणि LIVE ट्रेड्स स्वतंत्रपणे मोजले जातात, जेणेकरून Paper टेस्टिंगमुळे Live सर्किट ब्रेकर
    (किंवा उलट) चुकीने ट्रिगर होणार नाही."""
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT COALESCE(SUM(realized_pnl),0) FROM live_trades WHERE symbol=? AND trade_date=? AND status='CLOSED' AND COALESCE(mode,'LIVE')=?",
        (symbol, today_str, trading_mode),
    )
    total_pnl = cur.fetchone()[0]
    cur.execute(
        "SELECT COUNT(*) FROM live_trades WHERE symbol=? AND trade_date=? AND COALESCE(mode,'LIVE')=?",
        (symbol, today_str, trading_mode),
    )
    total_trades_today = cur.fetchone()[0]
    conn.close()
    return total_pnl, total_trades_today


def get_live_positions_with_mtm(access_token, symbol, mode_filter=None):
    """
    सर्व OPEN पोझिशन्ससाठी सद्य LTP आणून खरा (real) MTM P&L काढणे — Positions टॅबसाठी,
    अगदी ब्रोकर टर्मिनलसारखं (Entry, LTP, Qty, MTM ₹, MTM %).
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    query = """SELECT trade_id, mode, trading_style, strategy, legs_json, lots, lot_size, net_credit,
                      max_profit, max_loss, entry_time, strikes_summary
               FROM live_trades WHERE symbol=? AND status='OPEN'"""
    params = [symbol]
    if mode_filter:
        query += " AND COALESCE(mode,'LIVE')=?"
        params.append(mode_filter)
    query += " ORDER BY entry_time DESC"
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    if not rows:
        return pd.DataFrame()

    all_keys = set()
    parsed = []
    for r in rows:
        legs = json.loads(r[4]) if r[4] else []
        for leg in legs:
            all_keys.add(leg["instrument_key"])
        parsed.append((r, legs))

    ltp_map = fetch_ltp_map(access_token, list(all_keys)) if all_keys else {}

    records = []
    for (trade_id, mode, style, strategy, legs_json, lots, lot_size, net_credit, max_profit, max_loss, entry_time, strikes_summary), legs in parsed:
        mtm, mtm_pct = None, None
        if legs:
            current_ltps = {leg["instrument_key"]: ltp_map.get(leg["instrument_key"]) for leg in legs}
            if all(v is not None for v in current_ltps.values()):
                cost_to_close_now = sum(
                    current_ltps[leg["instrument_key"]] * (1 if leg["transaction_type"] == "SELL" else -1)
                    for leg in legs
                )
                mtm = round((net_credit - cost_to_close_now) * lots * lot_size, 2)
                if max_loss:
                    mtm_pct = round((mtm / (max_loss)) * 100, 1) if mtm < 0 else round((mtm / max_profit) * 100, 1) if max_profit else None
        records.append({
            "Trade ID": trade_id, "Mode": mode or "LIVE", "Style": style or "INTRADAY",
            "Strategy": strategy, "Legs": strikes_summary, "Lots": lots,
            "Entry Time": entry_time, "MTM (Rs)": mtm, "MTM (%)": mtm_pct,
        })
    return pd.DataFrame(records)


def get_performance_summary(symbol, mode_filter=None, style_filter=None):
    """
    बंद झालेल्या (CLOSED) ट्रेड्सवरून Win Rate, Avg P&L, Profit Factor वगैरे मूळ कामगिरी आकडे काढणे.
    """
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT realized_pnl FROM live_trades WHERE symbol=? AND status='CLOSED' AND realized_pnl IS NOT NULL"
    params = [symbol]
    if mode_filter:
        query += " AND COALESCE(mode,'LIVE')=?"
        params.append(mode_filter)
    if style_filter:
        query += " AND COALESCE(trading_style,'INTRADAY')=?"
        params.append(style_filter)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    if df.empty:
        return {"total_trades": 0}

    pnls = df["realized_pnl"]
    wins = pnls[pnls > 0]
    losses = pnls[pnls <= 0]
    gross_profit = wins.sum()
    gross_loss = abs(losses.sum())

    return {
        "total_trades": len(pnls),
        "win_count": len(wins), "loss_count": len(losses),
        "win_rate": round(len(wins) / len(pnls) * 100, 1) if len(pnls) else None,
        "total_pnl": round(pnls.sum(), 2),
        "avg_pnl": round(pnls.mean(), 2),
        "avg_win": round(wins.mean(), 2) if len(wins) else None,
        "avg_loss": round(losses.mean(), 2) if len(losses) else None,
        "best_trade": round(pnls.max(), 2),
        "worst_trade": round(pnls.min(), 2),
        "profit_factor": round(gross_profit / gross_loss, 2) if gross_loss > 0 else None,
    }


def get_equity_curve_data(symbol, mode_filter=None, style_filter=None):
    """वेळेनुसार संचयी (cumulative) वास्तविक P&L — Equity Curve चार्टसाठी."""
    conn = sqlite3.connect(DB_PATH)
    query = """SELECT exit_time, realized_pnl FROM live_trades
               WHERE symbol=? AND status='CLOSED' AND realized_pnl IS NOT NULL AND exit_time IS NOT NULL"""
    params = [symbol]
    if mode_filter:
        query += " AND COALESCE(mode,'LIVE')=?"
        params.append(mode_filter)
    if style_filter:
        query += " AND COALESCE(trading_style,'INTRADAY')=?"
        params.append(style_filter)
    query += " ORDER BY exit_time ASC"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    if df.empty:
        return df
    df["exit_time"] = pd.to_datetime(df["exit_time"])
    df["cumulative_pnl"] = df["realized_pnl"].cumsum()
    return df


def get_performance_by_group(symbol, group_col, mode_filter=None):
    """strategy किंवा trading_style नुसार कामगिरीची विभागणी (Win Rate, Total P&L, Trade Count)."""
    conn = sqlite3.connect(DB_PATH)
    col_expr = f"COALESCE({group_col}, 'UNKNOWN')"
    query = f"""SELECT {col_expr} AS grp, realized_pnl FROM live_trades
                WHERE symbol=? AND status='CLOSED' AND realized_pnl IS NOT NULL"""
    params = [symbol]
    if mode_filter:
        query += " AND COALESCE(mode,'LIVE')=?"
        params.append(mode_filter)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    if df.empty:
        return pd.DataFrame()

    rows = []
    for grp, sub in df.groupby("grp"):
        wins = sub[sub["realized_pnl"] > 0]
        rows.append({
            "Group": grp, "Trades": len(sub),
            "Win Rate %": round(len(wins) / len(sub) * 100, 1),
            "Total P&L": round(sub["realized_pnl"].sum(), 2),
            "Avg P&L": round(sub["realized_pnl"].mean(), 2),
        })
    return pd.DataFrame(rows).sort_values("Total P&L", ascending=False)


def get_order_log(symbol, mode_filter=None, limit=100):
    """आजच्या (व अलीकडच्या) सर्व ऑर्डर्सची यादी — Orders टॅबसाठी (खऱ्या ब्रोकर Order Book सारखं)."""
    conn = sqlite3.connect(DB_PATH)
    query = """SELECT placed_at AS "Time", order_id AS "Order ID", trade_id AS "Trade ID", mode AS "Mode",
                      transaction_type AS "Action", order_type AS "Type", quantity AS "Qty",
                      price AS "Price", trigger_price AS "Trigger", status AS "Status", tag AS "Tag"
               FROM order_log WHERE symbol=?"""
    params = [symbol]
    if mode_filter:
        query += " AND mode=?"
        params.append(mode_filter)
    query += " ORDER BY placed_at DESC LIMIT ?"
    params.append(limit)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER

# --- Font setup ---
# Display text (titles, headers, key metrics, prose) uses Times-Roman/Times-Bold — these are base14
# PDF fonts (metrically equivalent to Times New Roman), always available, no embedding needed.
# Dense data tables keep using DejaVu Sans instead: switching every table cell to Times would mean
# wrapping each cell in a Paragraph just to mix in the ▲▼✓✗ symbol glyphs (Times/base14 fonts only
# cover WinAnsi/Latin-1, not these), which would bloat the option-chain table far past a usable width.
_RPT_FONT = "Times-Roman"
_RPT_FONT_BOLD = "Times-Bold"
_RPT_TABLE_FONT = "Helvetica"
_RPT_TABLE_FONT_BOLD = "Helvetica-Bold"
_RPT_FONT_MISSING_WARNING = None
try:
    _font_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    _reg_path = os.path.join(_font_dir, "DejaVuSans.ttf")
    _bold_path = os.path.join(_font_dir, "DejaVuSans-Bold.ttf")
    if os.path.exists(_reg_path) and os.path.exists(_bold_path):
        pdfmetrics.registerFont(TTFont("DejaVuSans", _reg_path))
        pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", _bold_path))
        _RPT_TABLE_FONT = "DejaVuSans"
        _RPT_TABLE_FONT_BOLD = "DejaVuSans-Bold"
    else:
        _RPT_FONT_MISSING_WARNING = (
            "WARNING: fonts/DejaVuSans.ttf and/or fonts/DejaVuSans-Bold.ttf not found — symbols "
            "(checkmarks, triangles, etc.) in this PDF will not render correctly. Add both font files "
            "to a 'fonts/' folder next to app.py in your repo."
        )
except Exception:
    _RPT_FONT_MISSING_WARNING = "WARNING: Error loading fonts — some symbols may not render correctly."

# --- Colour palette (TradingView-inspired, matches the live dashboard) ---
_C_BG_DARK = colors.HexColor("#131722")
_C_ACCENT = colors.HexColor("#2962FF")
_C_GREEN = colors.HexColor("#089981")
_C_GREEN_BG = colors.HexColor("#E3F6EF")
_C_RED = colors.HexColor("#F23645")
_C_RED_BG = colors.HexColor("#FDECEE")
_C_AMBER = colors.HexColor("#D68A00")
_C_AMBER_BG = colors.HexColor("#FDF3DC")
_C_GREY = colors.HexColor("#787B86")
_C_GREY_BG = colors.HexColor("#F2F2F2")
_C_ACCENT_BG = colors.HexColor("#E8EFFF")
_SECTION_COLORS = [colors.HexColor("#2962FF"), colors.HexColor("#7E57C2"), colors.HexColor("#00897B"),
                    colors.HexColor("#D68A00"), colors.HexColor("#E64A19")]

_rpt_styles = getSampleStyleSheet()
_rpt_h1 = ParagraphStyle("rpt_h1", fontName=_RPT_FONT_BOLD, fontSize=24, leading=28, textColor=colors.white)
_rpt_h1_sub = ParagraphStyle("rpt_h1_sub", fontName=_RPT_FONT, fontSize=12, leading=16, textColor=colors.HexColor("#B8BEC9"))
_rpt_h2 = ParagraphStyle("rpt_h2", fontName=_RPT_FONT_BOLD, fontSize=16, leading=19, textColor=colors.white, spaceBefore=0, spaceAfter=0)
_rpt_h2_bt = ParagraphStyle("rpt_h2_bt", fontName=_RPT_FONT_BOLD, fontSize=18, leading=22, textColor=colors.white, spaceBefore=0, spaceAfter=0)
_rpt_h3 = ParagraphStyle("rpt_h3", fontName=_RPT_FONT_BOLD, fontSize=12, leading=15, textColor=colors.HexColor("#333333"), spaceBefore=6, spaceAfter=3)
_rpt_normal = ParagraphStyle("rpt_normal", fontName=_RPT_FONT, fontSize=11.5, leading=15, alignment=TA_LEFT)
_rpt_meta = ParagraphStyle("rpt_meta", fontName=_RPT_FONT, fontSize=11.5, leading=15, textColor=colors.HexColor("#555555"))
_rpt_value_big = ParagraphStyle("rpt_value_big", fontName=_RPT_FONT_BOLD, fontSize=18, leading=22, textColor=_C_BG_DARK)
_rpt_footer = ParagraphStyle("rpt_footer", fontName=_RPT_FONT, fontSize=8, leading=11, textColor=colors.HexColor("#888888"))
_rpt_badge_green = ParagraphStyle("rpt_badge_green", fontName=_RPT_FONT_BOLD, fontSize=14, leading=18, textColor=_C_GREEN, alignment=TA_CENTER)
_rpt_badge_red = ParagraphStyle("rpt_badge_red", fontName=_RPT_FONT_BOLD, fontSize=14, leading=18, textColor=_C_RED, alignment=TA_CENTER)
_rpt_badge_grey = ParagraphStyle("rpt_badge_grey", fontName=_RPT_FONT_BOLD, fontSize=14, leading=18, textColor=_C_GREY, alignment=TA_CENTER)


def _section_header(text, idx, style=None):
    """Coloured full-width banner for each section heading — rotates through an accent palette."""
    color = _SECTION_COLORS[idx % len(_SECTION_COLORS)]
    tbl = Table([[Paragraph(text, style or _rpt_h2)]], colWidths=[18 * cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return tbl


def _signal_style(text):
    """Colour classification for a status string — used for both badges and table row tints."""
    t = str(text).upper()
    if "BEARISH" in t or "BEARS" in t or t == "WRONG" or t == "SL":
        return _C_RED, _C_RED_BG
    if "PAPER" in t:
        return _C_ACCENT, _C_ACCENT_BG
    if "BULLISH" in t or "BULLS" in t or "LIVE" in t or t.startswith("[OK]") or t == "OK" or t == "CORRECT" or t == "TARGET":
        return _C_GREEN, _C_GREEN_BG
    if "NO TRADE" in t or "WEAKENING" in t or "[!]" in t or t == "OPEN":
        return _C_AMBER, _C_AMBER_BG
    if t.startswith("[X]") or t.startswith("[NO]"):
        return _C_RED, _C_RED_BG
    return _C_GREY, _C_GREY_BG


def build_report_chart_image(df, title, zone_info=None, width=620, height=420):
    """
    Render a candlestick chart to PNG via kaleido, annotated with BOS/CHoCH break line, Demand/Supply
    zones, and price-action overlays (Support/Resistance, Trendlines, Swing High/Low markers).
    Returns (image_bytes_or_None, description_text). Image is None (gracefully) if kaleido/Chrome isn't available.
    """
    if df is None or df.empty:
        return None, "No data available for this timeframe."
    try:
        fig = go.Figure(data=[go.Candlestick(
            x=df["timestamp"], open=df["open"], high=df["high"], low=df["low"], close=df["close"],
            increasing_line_color="#089981", decreasing_line_color="#F23645",
            showlegend=False,
        )])
        if zone_info:
            demand = zone_info.get("demand_zone")
            supply = zone_info.get("supply_zone")
            bos = zone_info.get("bos_choch")
            if demand:
                fig.add_hrect(y0=demand[0], y1=demand[1], fillcolor="#089981", opacity=0.15, line_width=0,
                               annotation_text="Demand", annotation_position="bottom left", annotation_font_size=9)
            if supply:
                fig.add_hrect(y0=supply[0], y1=supply[1], fillcolor="#F23645", opacity=0.15, line_width=0,
                               annotation_text="Supply", annotation_position="top left", annotation_font_size=9)
            if bos:
                line_color = "#089981" if bos["direction"] == "bullish" else "#F23645"
                fig.add_hline(y=bos["level"], line_dash="dash", line_color=line_color, line_width=1.6,
                               annotation_text=f"{bos['type']} ({bos['direction']})",
                               annotation_position="right", annotation_font_size=10, annotation_font_color=line_color)

        sr_levels, trendline_support, trendline_resistance = add_price_action_overlays(fig, df)
        description = describe_price_action(sr_levels, trendline_support, trendline_resistance, lang="en")

        fig.update_layout(
            title=title, template="plotly_white", width=width, height=height,
            margin=dict(l=10, r=110, t=36, b=10), xaxis_rangeslider_visible=False,
        )
        return fig.to_image(format="png", engine="kaleido", scale=3), description
    except Exception:
        return None, "Chart could not be generated."


def build_backtest_chart_image(df, bt_result, width=680, height=520):
    """
    Candlestick + Supertrend overlay + RSI-14 subplot + backtest entry markers (हिरवा त्रिकोण = योग्य
    दिशेने हललेला सिग्नल, लाल त्रिकोण = चुकीच्या दिशेने) — Backtest PDF रिपोर्टसाठी.
    """
    if df is None or df.empty:
        return None
    try:
        st_line, _ = calculate_supertrend(df, period=10, multiplier=3)
        rsi_series = calculate_rsi(df, period=14)

        # किंमतीच्या subplot साठी स्पष्ट y-range देणे आवश्यक आहे — नाहीतर Plotly कधीकधी अक्ष शून्यापर्यंत
        # ताणतो, आणि खऱ्या (अरुंद) किंमत-श्रेणीतल्या कँडल्स जवळजवळ अदृश्य/सपाट दिसतात (चाचणीत सापडलेली चूक).
        price_min = min(df["low"].min(), df["close"].min())
        price_max = max(df["high"].max(), df["close"].max())
        price_pad = (price_max - price_min) * 0.08 or price_max * 0.01

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.7, 0.3])
        fig.add_trace(go.Candlestick(
            x=df["timestamp"], open=df["open"], high=df["high"], low=df["low"], close=df["close"],
            increasing_line_color="#089981", decreasing_line_color="#F23645", showlegend=False,
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df["timestamp"], y=st_line, mode="lines", line=dict(color="#FF6D00", width=1.5), name="Supertrend",
        ), row=1, col=1)

        correct_signals = [s for s in bt_result["signals"] if s["correct"]]
        wrong_signals = [s for s in bt_result["signals"] if not s["correct"]]
        if correct_signals:
            fig.add_trace(go.Scatter(
                x=[s["entry_time"] for s in correct_signals], y=[s["entry_price"] for s in correct_signals],
                mode="markers", marker=dict(symbol="triangle-up", size=12, color="#089981", line=dict(width=1, color="white")),
                name="Correct Signal",
            ), row=1, col=1)
        if wrong_signals:
            fig.add_trace(go.Scatter(
                x=[s["entry_time"] for s in wrong_signals], y=[s["entry_price"] for s in wrong_signals],
                mode="markers", marker=dict(symbol="triangle-down", size=12, color="#F23645", line=dict(width=1, color="white")),
                name="Wrong Signal",
            ), row=1, col=1)

        fig.add_trace(go.Scatter(
            x=df["timestamp"], y=rsi_series, mode="lines", line=dict(color="#7E57C2", width=1.3), name="RSI-14",
        ), row=2, col=1)
        fig.add_hline(y=70, line_dash="dot", line_color="#F23645", opacity=0.5, row=2, col=1)
        fig.add_hline(y=30, line_dash="dot", line_color="#089981", opacity=0.5, row=2, col=1)

        fig.update_yaxes(range=[price_min - price_pad, price_max + price_pad], row=1, col=1)
        fig.update_yaxes(range=[0, 100], row=2, col=1)
        fig.update_layout(
            title="Price + Supertrend + Entry Signals (top) / RSI-14 (bottom)",
            template="plotly_white", width=width, height=height,
            margin=dict(l=10, r=10, t=50, b=10), xaxis_rangeslider_visible=False,
            legend=dict(orientation="h", y=1.08),
        )
        return fig.to_image(format="png", engine="kaleido", scale=3)
    except Exception:
        return None


def build_backtest_chart_image_rr(df, bt_result, width=680, height=520):
    """
    build_backtest_chart_image() ची Risk:Reward आवृत्ती — मार्कर्स outcome नुसार रंगवले जातात:
    हिरवा त्रिकोण (वर) = Target लागला, लाल त्रिकोण (खाली) = SL लागला, राखाडी वर्तुळ = अजून Open.
    """
    if df is None or df.empty:
        return None
    try:
        st_line, _ = calculate_supertrend(df, period=10, multiplier=3)
        rsi_series = calculate_rsi(df, period=14)

        price_min = min(df["low"].min(), df["close"].min())
        price_max = max(df["high"].max(), df["close"].max())
        price_pad = (price_max - price_min) * 0.08 or price_max * 0.01

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.7, 0.3])
        fig.add_trace(go.Candlestick(
            x=df["timestamp"], open=df["open"], high=df["high"], low=df["low"], close=df["close"],
            increasing_line_color="#089981", decreasing_line_color="#F23645", showlegend=False,
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df["timestamp"], y=st_line, mode="lines", line=dict(color="#FF6D00", width=1.5), name="Supertrend",
        ), row=1, col=1)

        target_signals = [s for s in bt_result["signals"] if s["outcome"] == "TARGET"]
        sl_signals = [s for s in bt_result["signals"] if s["outcome"] == "SL"]
        open_signals = [s for s in bt_result["signals"] if s["outcome"] == "OPEN"]
        if target_signals:
            fig.add_trace(go.Scatter(
                x=[s["entry_time"] for s in target_signals], y=[s["entry_price"] for s in target_signals],
                mode="markers", marker=dict(symbol="triangle-up", size=12, color="#089981", line=dict(width=1, color="white")),
                name="Target Hit",
            ), row=1, col=1)
        if sl_signals:
            fig.add_trace(go.Scatter(
                x=[s["entry_time"] for s in sl_signals], y=[s["entry_price"] for s in sl_signals],
                mode="markers", marker=dict(symbol="triangle-down", size=12, color="#F23645", line=dict(width=1, color="white")),
                name="SL Hit",
            ), row=1, col=1)
        if open_signals:
            fig.add_trace(go.Scatter(
                x=[s["entry_time"] for s in open_signals], y=[s["entry_price"] for s in open_signals],
                mode="markers", marker=dict(symbol="circle", size=9, color="#787B86", line=dict(width=1, color="white")),
                name="Still Open",
            ), row=1, col=1)

        fig.add_trace(go.Scatter(
            x=df["timestamp"], y=rsi_series, mode="lines", line=dict(color="#7E57C2", width=1.3), name="RSI-14",
        ), row=2, col=1)
        fig.add_hline(y=70, line_dash="dot", line_color="#F23645", opacity=0.5, row=2, col=1)
        fig.add_hline(y=30, line_dash="dot", line_color="#089981", opacity=0.5, row=2, col=1)

        fig.update_yaxes(range=[price_min - price_pad, price_max + price_pad], row=1, col=1)
        fig.update_yaxes(range=[0, 100], row=2, col=1)
        fig.update_layout(
            title="Price + Supertrend + Entry Signals (top) / RSI-14 (bottom)",
            template="plotly_white", width=width, height=height,
            margin=dict(l=10, r=10, t=50, b=10), xaxis_rangeslider_visible=False,
            legend=dict(orientation="h", y=1.08),
        )
        return fig.to_image(format="png", engine="kaleido", scale=3)
    except Exception:
        return None


_MISSING_GLYPH_MAP = {
    # DejaVu Sans (used throughout this PDF) doesn't include these newer colour-emoji codepoints —
    # verified by checking its cmap directly rather than assuming. Substituted with symbols that
    # ARE in DejaVu Sans; actual colour comes from the cell/text colouring in _signal_style(), not the glyph.
    "\U0001F7E2": "\u25B2", "\U0001F534": "\u25BC", "\U0001F7E1": "\u25B2", "\U0001F7E0": "\u25BC",
    "\u2705": "\u2713", "\U0001F6AB": "\u2717", "\u274C": "\u2717",
    "\U0001F3AF": "", "\U0001F9EC": "", "\U0001F4CA": "", "\U0001F4C4": "",
}


def _fix_missing_glyphs(s):
    """Swap emoji codepoints that DejaVu Sans can't render for ones it can (checked via cmap, not guessed)."""
    if not isinstance(s, str):
        return s
    for bad, good in _MISSING_GLYPH_MAP.items():
        s = s.replace(bad, good)
    return s


def _table_font_size(ncols):
    if ncols <= 3:
        return 10
    if ncols <= 5:
        return 9
    return 7.5


def df_to_reportlab_table(df, empty_msg="No data available.", max_rows=40, color_columns=None):
    """
    Convert a pandas DataFrame to a reportlab Table (or a Paragraph if empty).
    color_columns: optional list of column names whose cells get a colour tint based on their
    text content (bullish/green, bearish/red, weakening/amber) — this is what makes the OI and
    signal tables visually informative rather than just black-on-white grids.
    """
    if df is None or df.empty:
        return Paragraph(empty_msg, _rpt_normal)
    display_df = df.head(max_rows)
    font_size = _table_font_size(len(display_df.columns))
    columns = list(display_df.columns)
    raw_rows = display_df.astype(str).values.tolist()
    data = [columns] + [[_fix_missing_glyphs(v) for v in row] for row in raw_rows]
    tbl = Table(data, repeatRows=1, hAlign="LEFT")
    style_cmds = [
        ("FONTNAME", (0, 0), (-1, -1), _RPT_TABLE_FONT),
        ("FONTNAME", (0, 0), (-1, 0), _RPT_TABLE_FONT_BOLD),
        ("BACKGROUND", (0, 0), (-1, 0), _C_BG_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7f7f9")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if color_columns:
        for col_name in color_columns:
            if col_name not in columns:
                continue
            col_idx = columns.index(col_name)
            for row_idx, row_vals in enumerate(raw_rows, start=1):
                text_color, bg_color = _signal_style(row_vals[col_idx])
                style_cmds.append(("TEXTCOLOR", (col_idx, row_idx), (col_idx, row_idx), text_color))
                style_cmds.append(("BACKGROUND", (col_idx, row_idx), (col_idx, row_idx), bg_color))
                style_cmds.append(("FONTNAME", (col_idx, row_idx), (col_idx, row_idx), _RPT_TABLE_FONT_BOLD))
    tbl.setStyle(TableStyle(style_cmds))
    note = None
    if len(df) > max_rows:
        note = Paragraph(f"(showing first {max_rows} of {len(df)} rows)", _rpt_footer)
    return [tbl, note] if note else tbl


def _force_colors_by_label(rows, label_color_map):
    """
    rows मधील पहिल्या (label) column मध्ये दिलेला मजकूर शोधून त्याचा row-index काढणे, आणि त्यावरून
    _kv_table साठी force_colors dict तयार करणे — manual index मोजण्यापेक्षा (जिथे चूक होऊ शकते) सुरक्षित,
    कारण rows ची रचना बदलली तरी हे आपोआप योग्य row शोधतं.
    """
    label_to_idx = {r[0]: i for i, r in enumerate(rows)}
    force_colors = {}
    for label, color_pair in label_color_map.items():
        idx = label_to_idx.get(label)
        if idx is not None:
            force_colors[idx] = color_pair
    return force_colors


def _kv_table(rows, usable_width, key_ratio=0.35, color_value_rows=None, force_colors=None):
    """Two-column key/value table with a dark key column — colours specific value rows either by
    keyword (color_value_rows, via _signal_style) or explicitly (force_colors={row_idx: (text_color, bg_color)},
    for values like Max Profit/Max Loss whose text doesn't contain BULLISH/BEARISH for keyword matching)."""
    color_value_rows = color_value_rows or set()
    force_colors = force_colors or {}
    clean_rows = [[_fix_missing_glyphs(c) for c in row] for row in rows]
    tbl = Table(clean_rows, hAlign="LEFT", colWidths=[usable_width * key_ratio, usable_width * (1 - key_ratio)])
    style_cmds = [
        ("FONTNAME", (0, 0), (-1, -1), _RPT_TABLE_FONT),
        ("FONTNAME", (0, 0), (0, -1), _RPT_TABLE_FONT_BOLD),
        ("BACKGROUND", (0, 0), (0, -1), _C_BG_DARK), ("TEXTCOLOR", (0, 0), (0, -1), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 11.5), ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    for r in color_value_rows:
        text_color, bg_color = _signal_style(rows[r][1])
        style_cmds.append(("TEXTCOLOR", (1, r), (1, r), text_color))
        style_cmds.append(("BACKGROUND", (1, r), (1, r), bg_color))
        style_cmds.append(("FONTNAME", (1, r), (1, r), _RPT_TABLE_FONT_BOLD))
    for r, (text_color, bg_color) in force_colors.items():
        style_cmds.append(("TEXTCOLOR", (1, r), (1, r), text_color))
        style_cmds.append(("BACKGROUND", (1, r), (1, r), bg_color))
        style_cmds.append(("FONTNAME", (1, r), (1, r), _RPT_TABLE_FONT_BOLD))
        style_cmds.append(("FONTSIZE", (1, r), (1, r), 12.5))
    tbl.setStyle(TableStyle(style_cmds))
    return tbl


def generate_backtest_report_pdf_rr(symbol, trading_style_name, interval, from_date, to_date, sl_pct, rr_ratio, bt_df, bt_result):
    """
    Risk:Reward आधारित Signal Check चा PDF रिपोर्ट — Times-Bold 18pt Headers, Supertrend/RSI/Entry चार्ट
    (Target/SL/Open नुसार रंगवलेले मार्कर्स), स्पष्टीकरण, Multi-color Highlighting, No Wasted Space.
    """
    generated_at = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).strftime("%d-%b-%Y %H:%M:%S IST")
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.4 * cm, rightMargin=1.4 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    usable_width = A4[0] - 2.8 * cm
    story = []
    sec = [0]

    def next_section(text):
        story.append(_section_header(text, sec[0], style=_rpt_h2_bt))
        sec[0] += 1
        story.append(Spacer(1, 8))

    title_tbl = Table(
        [[Paragraph("A1 TRADING SYSTEM", _rpt_h1)], [Paragraph(f"{trading_style_name.title()} Signal Check Report", _rpt_h1_sub)]],
        colWidths=[18 * cm],
    )
    title_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _C_BG_DARK),
        ("LEFTPADDING", (0, 0), (-1, -1), 14), ("TOPPADDING", (0, 0), (-1, 0), 14),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 14), ("TOPPADDING", (0, 1), (-1, 1), 0),
    ]))
    story.append(title_tbl)
    story.append(Spacer(1, 10))

    meta_tbl = Table([[
        Paragraph(f"Symbol<br/><b>{symbol}</b>", _rpt_normal),
        Paragraph(f"Date Range<br/><b>{from_date} to {to_date}</b>", _rpt_normal),
        Paragraph(f"Timeframe<br/><b>{interval}</b>", _rpt_normal),
        Paragraph(f"Generated<br/><b>{generated_at}</b>", _rpt_normal),
    ]], colWidths=[usable_width / 4] * 4)
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _C_GREY_BG), ("GRID", (0, 0), (-1, -1), 0.4, colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 8))

    # --- Explanation ---
    next_section("Methodology & Explanation")
    story.append(Paragraph(
        "This check runs the Direction Engine's core structural logic (Market Structure -> Break -> "
        "Pullback -> Retest) walk-forward across historical index price data for the selected date range, "
        "using only data available up to each point in time (no lookahead bias). When a directional signal "
        f"fires, a Stop-Loss ({sl_pct}% from entry) and a Target (Risk:Reward = 1:{rr_ratio}, i.e. Target "
        f"distance = SL distance x {rr_ratio}) are set, and the walk-forward check moves bar-by-bar to see "
        "which one gets touched first.",
        _rpt_normal,
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "ASSUMPTION: If a single bar's high-low range touches both the SL and the Target, this is treated "
        "conservatively as an SL hit (OHLC data alone cannot tell which was touched first within that bar).",
        _rpt_normal,
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "IMPORTANT LIMITATION: This tests directional signal accuracy and SL/Target behaviour on the INDEX "
        "price only, NOT actual credit-spread P&L. Historical option premiums for expired contracts are not "
        "available via Upstox's API (only the current/live option chain can be fetched).",
        ParagraphStyle("limitation", fontName=_RPT_FONT_BOLD, fontSize=11.5, leading=15, textColor=_C_RED),
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "OI DATA NOTE: This check uses index price data only. Historical Put-Call OI snapshots are only "
        "available from whenever this app started recording them — there is no historical OI data before "
        "that point, so OI-based gates (OI Confirmation Gate, OI-Price Matrix, PCR, Max Pain, Rollover) "
        "could NOT be included and are not reflected in the results above.",
        ParagraphStyle("oi_note", fontName=_RPT_FONT_BOLD, fontSize=11.5, leading=15, textColor=_C_AMBER),
    ))
    story.append(Spacer(1, 8))

    # --- Summary ---
    next_section("Summary")
    if bt_result["total"] == 0:
        story.append(Paragraph(
            f"No signals were found between {from_date} and {to_date} — this can genuinely happen (the "
            "market may not have presented a clean Break + Pullback + Retest setup in this window), not "
            "necessarily an error. The price chart below is still shown so you can visually check what the "
            "market actually did.",
            _rpt_normal,
        ))
    else:
        win_rate_display = f"{bt_result['win_rate']}%" if bt_result["win_rate"] is not None else "N/A (no signals decided yet)"
        win_color = _C_GREEN if (bt_result["win_rate"] or 0) >= 50 else _C_RED
        win_bg = _C_GREEN_BG if (bt_result["win_rate"] or 0) >= 50 else _C_RED_BG
        summary_rows = [
            ["Total Signals", str(bt_result["total"])],
            ["Win Rate (Target vs SL)", win_rate_display],
            ["Target Hit / SL Hit / Still Open", f"{bt_result['target_count']} / {bt_result['sl_count']} / {bt_result['open_count']}"],
            ["Bullish / Bearish Signals", f"{bt_result['bullish_count']} / {bt_result['bearish_count']}"],
            ["SL % Used", f"{sl_pct}%"],
            ["Risk:Reward Used", f"1:{rr_ratio}"],
        ]
        force_colors = _force_colors_by_label(summary_rows, {"Win Rate (Target vs SL)": (win_color, win_bg)})
        story.append(_kv_table(summary_rows, usable_width, key_ratio=0.45, force_colors=force_colors))
    story.append(Spacer(1, 8))

    # --- Chart (always shown, even with 0 signals) ---
    next_section("Chart: Price + Supertrend + Entry Signals + RSI-14")
    chart_bytes = build_backtest_chart_image_rr(bt_df, bt_result)
    if chart_bytes:
        img_w = usable_width
        img_h = img_w * 520 / 680
        story.append(RLImage(io.BytesIO(chart_bytes), width=img_w, height=img_h))
        if bt_result["total"] > 0:
            story.append(Paragraph(
                "Green triangle (up) = Target hit. Red triangle (down) = SL hit. Grey circle = still open "
                "(neither hit within the hold window). Orange line = Supertrend(10, 3). Bottom panel = "
                "RSI-14 with 70/30 overbought/oversold reference lines.",
                _rpt_footer,
            ))
        else:
            story.append(Paragraph(
                "No entry markers are shown since no signals fired in this window. Orange line = "
                "Supertrend(10, 3). Bottom panel = RSI-14 with 70/30 overbought/oversold reference lines.",
                _rpt_footer,
            ))
    else:
        story.append(Paragraph(
            "Chart could not be generated (kaleido package unavailable or image export failed). "
            "Add 'kaleido==0.2.1' to requirements.txt.", _rpt_normal,
        ))
    story.append(Spacer(1, 8))

    # --- Signal log (only when there are signals to show) ---
    if bt_result["total"] > 0:
        next_section("Signal Log")
        sig_df = pd.DataFrame(bt_result["signals"])
        sig_df["entry_time"] = sig_df["entry_time"].astype(str)
        sig_df = sig_df.rename(columns={
            "entry_time": "Entry Time", "direction": "Direction", "entry_price": "Entry Price",
            "sl_price": "SL Price", "target_price": "Target Price", "outcome": "Outcome",
            "exit_price": "Exit Price", "bars_to_exit": "Bars to Exit",
        })
        t = df_to_reportlab_table(sig_df, color_columns=["Direction", "Outcome"])
        story.extend(t if isinstance(t, list) else [t])

    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Generated by the AMW A1 Trading System (app.py). This is a signal-accuracy check for research "
        "purposes, not investment advice.",
        _rpt_footer,
    ))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()


def generate_backtest_report_pdf(symbol, bt_timeframe, bt_forward_bars, bt_min_move, bt_df, bt_result):
    """
    Signal Backtest चा PDF रिपोर्ट — Times-Bold 18pt Headers, Supertrend/RSI/Entry चार्ट, स्पष्टीकरण,
    Multi-color Highlighting, आणि जबरदस्तीने पेज-ब्रेक्स नाहीत (No Wasted Space).
    """
    generated_at = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).strftime("%d-%b-%Y %H:%M:%S IST")
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.4 * cm, rightMargin=1.4 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    usable_width = A4[0] - 2.8 * cm
    story = []
    sec = [0]

    def next_section(text):
        story.append(_section_header(text, sec[0], style=_rpt_h2_bt))
        sec[0] += 1
        story.append(Spacer(1, 8))

    title_tbl = Table(
        [[Paragraph("A1 TRADING SYSTEM", _rpt_h1)], [Paragraph("Signal Backtest Report", _rpt_h1_sub)]],
        colWidths=[18 * cm],
    )
    title_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _C_BG_DARK),
        ("LEFTPADDING", (0, 0), (-1, -1), 14), ("TOPPADDING", (0, 0), (-1, 0), 14),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 14), ("TOPPADDING", (0, 1), (-1, 1), 0),
    ]))
    story.append(title_tbl)
    story.append(Spacer(1, 10))

    meta_tbl = Table([[
        Paragraph(f"Symbol<br/><b>{symbol}</b>", _rpt_normal),
        Paragraph(f"Timeframe<br/><b>{bt_timeframe}</b>", _rpt_normal),
        Paragraph(f"Forward Bars<br/><b>{bt_forward_bars}</b>", _rpt_normal),
        Paragraph(f"Generated<br/><b>{generated_at}</b>", _rpt_normal),
    ]], colWidths=[usable_width / 4] * 4)
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _C_GREY_BG), ("GRID", (0, 0), (-1, -1), 0.4, colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 8))

    # --- Explanation ---
    next_section("Methodology & Explanation")
    story.append(Paragraph(
        "This backtest runs the Direction Engine's core structural logic (Market Structure -> Break -> "
        "Pullback -> Retest) walk-forward across historical index price data, using only data available "
        "up to each point in time (no lookahead bias — verified: each signal's entry price exactly matches "
        f"the actual close at that historical bar). When a directional signal fires, the index price "
        f"{bt_forward_bars} bar(s) later is checked against a minimum move threshold of {bt_min_move}% to "
        "determine whether the direction was correct.",
        _rpt_normal,
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "IMPORTANT LIMITATION: This tests directional signal accuracy only, NOT actual credit-spread P&L. "
        "Historical option premiums for expired contracts are not available via Upstox's API (only the "
        "current/live option chain can be fetched) — so an accurate historical P&L backtest of the actual "
        "options strategies is not possible with this data source.",
        ParagraphStyle("limitation", fontName=_RPT_FONT_BOLD, fontSize=11.5, leading=15, textColor=_C_RED),
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "OI DATA NOTE: This backtest uses index price data only. Historical Put-Call OI snapshots are only "
        "available from whenever this app started recording them (visible in the OI Diff Tracker) — there is "
        "no historical OI data available before that point, so OI-based gates (OI Confirmation Gate, "
        "OI-Price Matrix, PCR, Max Pain, Rollover) could NOT be included in this backtest and are not "
        "reflected in the results above.",
        ParagraphStyle("oi_note", fontName=_RPT_FONT_BOLD, fontSize=11.5, leading=15, textColor=_C_AMBER),
    ))
    story.append(Spacer(1, 8))

    # --- Summary ---
    next_section("Summary")
    if bt_result["total"] == 0:
        story.append(Paragraph(
            "No signals were found for these settings — this can genuinely happen (the market may not have "
            "presented a clean Break + Pullback + Retest setup in this window), not necessarily an error. "
            "The price chart below is still shown so you can visually check what the market actually did.",
            _rpt_normal,
        ))
    else:
        win_color = _C_GREEN if bt_result["win_rate"] >= 50 else _C_RED
        win_bg = _C_GREEN_BG if bt_result["win_rate"] >= 50 else _C_RED_BG
        summary_rows = [
            ["Total Signals", str(bt_result["total"])],
            ["Win Rate (Direction Correct)", f"{bt_result['win_rate']}%"],
            ["Bullish / Bearish Signals", f"{bt_result['bullish_count']} / {bt_result['bearish_count']}"],
            ["Avg Move %", f"{bt_result['avg_move_pct']}%"],
            ["Avg Win Move %", f"{bt_result['avg_win_move_pct']}%" if bt_result["avg_win_move_pct"] is not None else "N/A"],
            ["Avg Loss Move %", f"{bt_result['avg_loss_move_pct']}%" if bt_result["avg_loss_move_pct"] is not None else "N/A"],
        ]
        force_colors = _force_colors_by_label(summary_rows, {"Win Rate (Direction Correct)": (win_color, win_bg)})
        story.append(_kv_table(summary_rows, usable_width, key_ratio=0.45, force_colors=force_colors))
    story.append(Spacer(1, 8))

    # --- Chart (always shown, even with 0 signals, so you can see why nothing fired) ---
    next_section("Chart: Price + Supertrend + Entry Signals + RSI-14")
    chart_bytes = build_backtest_chart_image(bt_df, bt_result)
    if chart_bytes:
        img_w = usable_width
        img_h = img_w * 520 / 680
        story.append(RLImage(io.BytesIO(chart_bytes), width=img_w, height=img_h))
        if bt_result["total"] > 0:
            story.append(Paragraph(
                "Green triangle (up) = signal where price moved in the predicted direction. Red triangle "
                "(down) = signal where it did not. Orange line = Supertrend(10, 3). Bottom panel = RSI-14 "
                "with 70/30 overbought/oversold reference lines.",
                _rpt_footer,
            ))
        else:
            story.append(Paragraph(
                "No entry markers are shown since no signals fired in this window. Orange line = "
                "Supertrend(10, 3). Bottom panel = RSI-14 with 70/30 overbought/oversold reference lines.",
                _rpt_footer,
            ))
    else:
        story.append(Paragraph(
            "Chart could not be generated (kaleido package unavailable or image export failed). "
            "Add 'kaleido==0.2.1' to requirements.txt.", _rpt_normal,
        ))
    story.append(Spacer(1, 8))

    # --- Signal log (only when there are signals to show) ---
    if bt_result["total"] > 0:
        next_section("Signal Log")
        sig_df = pd.DataFrame(bt_result["signals"])
        sig_df["entry_time"] = sig_df["entry_time"].astype(str)
        sig_df["correct"] = sig_df["correct"].map({True: "Correct", False: "Wrong"})
        sig_df = sig_df.rename(columns={
            "entry_time": "Entry Time", "direction": "Direction", "entry_price": "Entry Price",
            "exit_price": "Exit Price", "move_pct": "Move %", "correct": "Result",
        })
        t = df_to_reportlab_table(sig_df, color_columns=["Direction", "Result"])
        story.extend(t if isinstance(t, list) else [t])

    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Generated by the AMW A1 Trading System (app.py). This is a signal-accuracy backtest for research "
        "purposes, not investment advice.",
        _rpt_footer,
    ))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()


def generate_market_analysis_report_pdf(
    symbol, underlying_price, atm_strike,
    df_day, df_1h, df_style_tf, style_tf_label,
    structure_day, structure_1h, structure_style_tf,
    direction_final, sideways_info, last_st_dir_label, last_st_val, last_rsi,
    broke, broken_level, pulled_back, retested, rsi_check, confirmed_5m, zone,
    india_vix, vix_ok, vix_max_threshold,
    strategy_result, lots, lot_size, risk_amount, available_margin, risk_pct_per_trade, pop_threshold_pct,
    final_signal_text,
    chain_df, oi_hist_df, open_trades_df, closed_trades_df,
    news_data=None,
):
    """Full Market Analysis Report (OI data + multi-timeframe structure + BOS/CHoCH charts + news), in English, PDF bytes."""
    generated_at = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).strftime("%d-%b-%Y %H:%M:%S IST")
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.4 * cm, rightMargin=1.4 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    usable_width = A4[0] - 2.8 * cm
    story = []
    sec = [0]  # rolling section-colour index

    def next_section(text):
        story.append(_section_header(text, sec[0]))
        sec[0] += 1
        story.append(Spacer(1, 8))

    # --- Title banner ---
    title_tbl = Table(
        [[Paragraph("A1 TRADING SYSTEM", _rpt_h1)], [Paragraph("Market Analysis Report", _rpt_h1_sub)]],
        colWidths=[18 * cm],
    )
    title_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _C_BG_DARK),
        ("LEFTPADDING", (0, 0), (-1, -1), 14), ("TOPPADDING", (0, 0), (-1, 0), 14),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 14), ("TOPPADDING", (0, 1), (-1, 1), 0),
    ]))
    story.append(title_tbl)
    story.append(Spacer(1, 10))

    meta_tbl = Table([[
        Paragraph(f"Symbol<br/><b>{symbol}</b>", _rpt_normal),
        Paragraph(f"Spot Price<br/><b>Rs {underlying_price:,.2f}</b>", _rpt_normal),
        Paragraph(f"ATM Strike<br/><b>{atm_strike:.0f}</b>", _rpt_normal),
        Paragraph(f"Generated<br/><b>{generated_at}</b>", _rpt_normal),
    ]], colWidths=[usable_width / 4] * 4)
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), _C_GREY_BG), ("GRID", (0, 0), (-1, -1), 0.4, colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 10))
    if _RPT_FONT_MISSING_WARNING:
        story.append(Paragraph(_RPT_FONT_MISSING_WARNING, ParagraphStyle("warn", fontName="Helvetica-Bold", fontSize=9, textColor=_C_RED)))
        story.append(Spacer(1, 6))

    # --- 0. News ---
    next_section("Market News (National & International)")
    if news_data:
        for src in news_data:
            story.append(Paragraph(_fix_missing_glyphs(src["source"]), _rpt_h3))
            for h in src["headlines"]:
                story.append(Paragraph(f"\u2022 {_fix_missing_glyphs(h['title'])}", _rpt_normal))
            story.append(Spacer(1, 4))
    else:
        story.append(Paragraph("News unavailable (feed unreachable or network error).", _rpt_normal))
    story.append(Spacer(1, 8))

    # --- 1. Multi-timeframe structure ---
    next_section(f"Multi-Timeframe Market Structure (Day / 1H / {style_tf_label})")
    structure_rows = [["Timeframe", "Structure", "Last Swing High", "Last Swing Low"]]
    tf_panels = [("1 Day", structure_day), ("1 Hour", structure_1h)]
    if style_tf_label not in ("Daily", "1 Hour"):
        tf_panels.append((style_tf_label, structure_style_tf))
    for label, s in tf_panels:
        structure_rows.append([label, s["structure"], str(s.get("last_swing_high") or "-"), str(s.get("last_swing_low") or "-")])
    st_tbl = df_to_reportlab_table(pd.DataFrame(structure_rows[1:], columns=structure_rows[0]), color_columns=["Structure"])
    story.extend(st_tbl if isinstance(st_tbl, list) else [st_tbl])
    story.append(Spacer(1, 8))

    # --- 2. Charts ---
    next_section("Charts: BOS/CHoCH, Support/Resistance, Trendlines & Demand-Supply Zones (per timeframe)")
    any_chart = False
    chart_panels = [(df_day, "Daily"), (df_1h, "1 Hour")]
    if style_tf_label not in ("Daily", "1 Hour"):
        chart_panels.append((df_style_tf, style_tf_label))
    for df_c, label in chart_panels:
        zone_info = analyze_chart_zones(df_c) if df_c is not None and not df_c.empty else None
        img_bytes, price_action_desc = build_report_chart_image(df_c, f"{symbol} - {label}", zone_info=zone_info)
        if img_bytes:
            img_w = usable_width
            img_h = img_w * 420 / 620
            story.append(RLImage(io.BytesIO(img_bytes), width=img_w, height=img_h))
            if zone_info and zone_info.get("bos_choch"):
                b = zone_info["bos_choch"]
                arrow = "\u25B2" if b["direction"] == "bullish" else "\u25BC"
                color = _C_GREEN if b["direction"] == "bullish" else _C_RED
                story.append(Paragraph(
                    f"{label}: {arrow} {b['type']} ({b['direction']}) @ {b['level']:,.2f}",
                    ParagraphStyle("bos", fontName=_RPT_FONT_BOLD, fontSize=9.5, textColor=color),
                ))
            story.append(Paragraph(f"<i>{price_action_desc}</i>", ParagraphStyle("pa_desc", fontName=_RPT_FONT, fontSize=9, textColor=colors.HexColor("#555555"))))
            story.append(Spacer(1, 10))
            any_chart = True
    if not any_chart:
        story.append(Paragraph(
            "Charts could not be generated (kaleido package unavailable or image export failed). "
            "Add 'kaleido==0.2.1' to requirements.txt.", _rpt_normal,
        ))

    # --- 3. Direction Engine / Technical ---
    next_section("Direction Engine & Technical Analysis")
    rsi_str = f"{rsi_check['rsi']:.1f}" if rsi_check.get("rsi") is not None else "-"
    check = "\u2713"
    cross = "\u2717"
    rsi_zone_label = "Overbought" if (rsi_check.get("rsi") or 0) >= 70 else ("Oversold" if (rsi_check.get("rsi") or 100) <= 30 else "Neutral zone")
    tech_rows = [
        ["Direction Engine Output", direction_final or "NEUTRAL / insufficient data"],
        [f"Supertrend ({style_tf_label})", f"{last_st_dir_label} (Level: {last_st_val:,.2f})"],
        ["RSI-14", f"{last_rsi:.1f} ({rsi_zone_label})"],
        ["Break Detection", (f"{check} Broken" if broke else f"{cross} Not broken") + (f" (level: {broken_level:,.2f})" if broken_level else "")],
        ["Pullback / Retest", f"{check if pulled_back else cross} / {check if retested else cross}"],
        ["RSI Momentum", (f"{check} Aligned" if rsi_check['momentum_ok'] else f"{cross} Not aligned") + f" (RSI: {rsi_str})"],
        ["RSI Divergence", rsi_check["divergence"]],
        ["5M Confirmation", check if confirmed_5m else cross],
        ["Supply/Demand Zone", str(zone) if zone else "-"],
    ]
    if sideways_info is not None:
        tech_rows.append(["Sideways Range %", str(sideways_info.get("range_pct"))])
        tech_rows.append(["Sideways Qualified", (f"{check} " + sideways_info["strategy_type"]) if sideways_info["is_sideways"] else cross])

    tech_force_colors = _force_colors_by_label(tech_rows, {
        "RSI-14": (_C_AMBER, _C_AMBER_BG) if rsi_zone_label != "Neutral zone" else (_C_GREY, _C_GREY_BG),
    })
    story.append(_kv_table(tech_rows, usable_width, color_value_rows={0}, force_colors=tech_force_colors))
    story.append(Spacer(1, 8))

    # --- 4 & 5. OI data ---
    next_section("Option Chain OI Data (ATM +/- 6 strikes)")
    t = df_to_reportlab_table(chain_df, color_columns=["Dominance"])
    story.extend(t if isinstance(t, list) else [t])
    story.append(Spacer(1, 10))

    next_section("Put-Call OI Diff Tracker (today, every 10 minutes)")
    t = df_to_reportlab_table(oi_hist_df, color_columns=["Signal"])
    story.extend(t if isinstance(t, list) else [t])

    # --- 6. VIX & Strategy Selection ---
    next_section("India VIX Filter & Strategy Selection")
    vix_str = f"{india_vix:.2f}" if india_vix is not None else "unavailable"
    vix_status = "OK for trading" if vix_ok else "NO TRADE"
    vix_color = _C_GREEN if vix_ok else _C_RED
    vix_color_hex = "#089981" if vix_ok else "#F23645"
    story.append(Paragraph(
        f"India VIX: <b>{vix_str}</b> (max threshold: {vix_max_threshold}) &mdash; "
        f"<font color='{vix_color_hex}'><b>{vix_status}</b></font>", _rpt_value_big,
    ))
    story.append(Spacer(1, 8))

    if strategy_result:
        legs = normalize_legs(strategy_result)
        pop_display = strategy_result.get("short_pop_pct", strategy_result.get("combined_pop_pct"))
        strat_rows = [["Strategy", strategy_result["strategy"].replace("_", " ")]]
        for leg in legs:
            strat_rows.append([leg["role"].replace("_", " ").title(), f"{leg['strike']:.0f} ({leg['transaction_type']})"])
        strat_rows += [
            ["PoP (approx)", f"{pop_display}%"],
            ["Net Credit / unit", f"Rs {strategy_result['net_credit']:.2f}"],
            ["Max Profit / lot", f"Rs {strategy_result['max_profit'] * lot_size:,.0f}" if lot_size else f"Rs {strategy_result['max_profit']:.2f}"],
            ["Max Loss / lot", f"Rs {strategy_result['max_loss'] * lot_size:,.0f}" if lot_size else f"Rs {strategy_result['max_loss']:.2f}"],
            ["PoP Threshold used", f"{pop_threshold_pct}%"],
            ["Available Margin", f"Rs {available_margin:,.0f}" if available_margin is not None else "unavailable"],
            ["Risk % / Amount", f"{risk_pct_per_trade}% (Rs {risk_amount:,.0f})"],
            ["Position Size", f"{lots} lot(s)"],
        ]
        force_colors = _force_colors_by_label(strat_rows, {
            "PoP (approx)": (_C_GREEN, _C_GREEN_BG),
            "Max Profit / lot": (_C_GREEN, _C_GREEN_BG),
            "Max Loss / lot": (_C_RED, _C_RED_BG),
            "Position Size": (_C_ACCENT, _C_ACCENT_BG),
        })
        story.append(_kv_table(strat_rows, usable_width, key_ratio=0.4, force_colors=force_colors))
    else:
        story.append(Paragraph(
            "No strategy was selected at this time (gates incomplete, sideways conditions not met, or PoP threshold not met).",
            _rpt_normal,
        ))

    # --- 7. Final Signal ---
    story.append(Spacer(1, 10))
    next_section("Final A1 Signal")
    sig_color, sig_bg = _signal_style(final_signal_text)
    sig_tbl = Table([[Paragraph(_fix_missing_glyphs(final_signal_text),
                       ParagraphStyle("finalsig", fontName=_RPT_FONT_BOLD, fontSize=18, leading=22, textColor=sig_color))]],
                     colWidths=[usable_width])
    sig_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), sig_bg), ("BOX", (0, 0), (-1, -1), 1, sig_color),
        ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(sig_tbl)

    # --- 8. Live Trades ---
    next_section("Live Trades Log")
    story.append(Paragraph("Currently Open Trades", _rpt_h3))
    t = df_to_reportlab_table(open_trades_df, "No open trades right now.")
    story.extend(t if isinstance(t, list) else [t])
    story.append(Spacer(1, 8))
    story.append(Paragraph("Trades Closed Today", _rpt_h3))
    t = df_to_reportlab_table(closed_trades_df, "No trades closed yet today.")
    story.extend(t if isinstance(t, list) else [t])

    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "This report was generated automatically by the AMW A1 Trading System (app.py) for personal "
        "record-keeping and as an audit trail for trading decisions. This is not investment advice.",
        _rpt_footer,
    ))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()






st.sidebar.title("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])

# --- नवीन टाइमफ्रेम निवडण्याची सुविधा ---
timeframe_option = st.sidebar.selectbox("चार्ट टाईमफ्रेम (Timeframe):", ["1minute", "30minute", "day"], index=1)

# --- चार्ट टाईप निवडण्याची सुविधा (Candlestick / Line) ---
chart_type = st.sidebar.radio("चार्ट टाईप:", ["Candlestick", "Line"], index=0, horizontal=True)


secrets_token = ""
try:
    if "upstox" in st.secrets and "access_token" in st.secrets["upstox"]:
        secrets_token = st.secrets["upstox"]["access_token"]
except Exception:
    pass  # secrets.toml अस्तित्वात नसेल तर st.secrets स्वतःच exception देतो — तेव्हा manual token entry वर पडणे

token_input = st.sidebar.text_input("Upstox Access Token:", value=secrets_token, type="password")
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (5 Minutes)", value=True)

# --- ६.५ A1 स्ट्रॅटेजी व लाईव्ह एक्झिक्युशन सेटिंग्ज ---
st.sidebar.markdown("---")
st.sidebar.title("🎯 A1 Strategy Engine सेटिंग्ज")
lot_size = st.sidebar.number_input("Lot Size (सध्या NIFTY = 65, अधिकृत NSE सर्क्युलर तपासा)", min_value=1, value=65, step=1)
risk_pct_per_trade = st.sidebar.slider("Risk % per Trade (उपलब्ध मार्जिनपैकी)", 0.5, 10.0, 2.0, step=0.5)
hedge_width_points = st.sidebar.number_input("Hedge Width (points, लाँग लेग शॉर्ट लेगपासून किती दूर)", min_value=50, value=100, step=50)
pop_threshold_pct = st.sidebar.slider("PoP Threshold (%) — किमान Probability of Profit", 50, 95, 70, step=5)
sl_pct_of_max_loss = st.sidebar.slider("Stop-Loss (% of Max Loss)", 10, 100, 30, step=5)
target_pct_of_max_profit = st.sidebar.slider("Profit Target (% of Max Profit)", 10, 100, 50, step=5)
vix_max_threshold = st.sidebar.number_input("India VIX कमाल मर्यादा (यापेक्षा जास्त = No Trade)", min_value=10.0, value=20.0, step=0.5)

st.sidebar.markdown("##### 🦋 Sideways (Iron Condor / Butterfly) सेटिंग्ज")
sideways_tight_range_pct = st.sidebar.number_input("घट्ट रेंज मर्यादा % (यापेक्षा कमी = Iron Butterfly)", min_value=0.1, value=0.6, step=0.1)
sideways_max_range_pct = st.sidebar.number_input("कमाल Sideways रेंज % (यापेक्षा जास्त = अजिबात Sideways ट्रेड नाही)", min_value=0.5, value=1.5, step=0.1)
st.sidebar.markdown("##### ⏱️ Trading Style")
trading_style_choice = st.sidebar.radio(
    "Intraday की Swing?",
    ["⚡ Intraday (त्याच दिवशी स्क्वेअर-ऑफ)", "🌙 Swing (एक दिवसापेक्षा जास्त काळ होल्ड)"],
    index=0,
)
trading_style = "INTRADAY" if "Intraday" in trading_style_choice else "SWING"

if trading_style == "INTRADAY":
    product_type = "I"
    eod_squareoff_time = st.sidebar.time_input("EOD Square-off वेळ (IST)", value=datetime.time(15, 15))
    entry_cutoff_time = st.sidebar.time_input("नवीन एंट्री बंद करण्याची वेळ (IST)", value=datetime.time(15, 0))
    st.sidebar.caption(
        f"Intraday मोड: Product Type आपोआप 'I' — नवीन एंट्री {entry_cutoff_time.strftime('%H:%M')} नंतर बंद, "
        f"आणि उघड्या पोझिशन्स {eod_squareoff_time.strftime('%H:%M')} ला आपोआप स्क्वेअर-ऑफ होतील."
    )

    st.sidebar.markdown("##### 🧭 OI Confirmation Gate (Intraday)")
    enable_oi_gate = st.sidebar.checkbox("OI Diff Tracker सिग्नल एंट्री गेट म्हणून वापरा", value=True)
    oi_gate_strictness_choice = st.sidebar.radio(
        "Strictness",
        ["A — Conflict Filter (शिफारस केलेले)", "B — Strict Confirmation"],
        index=0,
    )
    oi_gate_strictness = "A" if "A" in oi_gate_strictness_choice else "B"
    enable_oi_early_exit = st.sidebar.checkbox("OI उलट फिरल्यास लवकर Exit करा (फक्त Directional स्प्रेड्ससाठी)", value=True)
    enable_swing_oi_gate = False
    swing_max_opposing_signals = 1
    st.sidebar.caption(
        "A: फक्त सक्रिय विरोध (उलट दिशेचा OI) असेल तरच ब्लॉक — Weakening/Neutral पास होतात. "
        "B: फक्त पूर्ण जुळणी असेल तरच पास (कमी पण जास्त खात्रीचे ट्रेड्स)."
    )
else:
    product_type = "D"
    eod_squareoff_time = None
    entry_cutoff_time = None
    enable_oi_gate = False
    oi_gate_strictness = "A"
    enable_oi_early_exit = False
    st.sidebar.caption("Swing मोड: Product Type आपोआप 'D' (Carryforward) — पोझिशन्स SL/Target लागेपर्यंत अनेक दिवस उघड्या राहू शकतात, कोणताही EOD स्क्वेअर-ऑफ नाही.")

    st.sidebar.markdown("##### 🧭 OI+PCR+MaxPain+Rollover Gate (Swing)")
    enable_swing_oi_gate = st.sidebar.checkbox("चारही Professional OI सिग्नल्स एंट्री गेट म्हणून वापरा", value=True)
    swing_max_opposing_signals = st.sidebar.slider(
        "कमाल विरोधी सिग्नल्स (यापेक्षा जास्त विरोध असेल तरच ब्लॉक)", min_value=0, max_value=3, value=1,
    )
    st.sidebar.caption(
        "OI-Price Matrix (day-over-day) + PCR Contrarian + Max Pain + Rollover (Cost-of-Carry) — हे चार सिग्नल्स "
        "मोजून, दिशेच्या विरोधात जाणाऱ्या सिग्नल्सची संख्या वरील मर्यादेपेक्षा जास्त असेल तरच एंट्री ब्लॉक होते. "
        "Rollover फक्त वर 'Advanced OI Analysis' मध्ये बटण दाबून fetch केलेला असेल तरच या गेटमध्ये मोजला जातो."
    )

max_trades_per_day = st.sidebar.number_input("दिवसाला जास्तीत जास्त ट्रेड्स", min_value=1, value=3, step=1)
max_daily_loss = st.sidebar.number_input("दैनिक कमाल तोटा ₹ (Circuit Breaker)", min_value=500, value=5000, step=500)

st.sidebar.markdown("### 🎮 Trading Mode")
trading_mode_choice = st.sidebar.radio(
    "मोड निवडा", ["📝 PAPER (Simulated — खरे पैसे नाहीत)", "🔴 LIVE (Real Money)"], index=0,
)
trading_mode = "LIVE" if "LIVE" in trading_mode_choice else "PAPER"

if trading_mode == "PAPER":
    enable_live_trading = True
    confirm_live_trading = True
    st.sidebar.info(
        "📝 Paper Trading Mode चालू आहे — सर्व सिग्नल्स आपोआप execute होतील, पण **कोणताही खरा ऑर्डर Upstox कडे "
        "जाणार नाही**. Entry/Exit किंमती खऱ्या मार्केट LTP वरूनच घेतल्या जातात, त्यामुळे निकाल realistic असतील."
    )
else:
    enable_live_trading = st.sidebar.checkbox("ENABLE LIVE TRADING (खरे पैसे, खरे ऑर्डर्स)", value=False)
    confirm_live_trading = False
    if enable_live_trading:
        confirm_live_trading = st.sidebar.checkbox("मला समजते — यामुळे माझ्या खऱ्या Upstox खात्यातून खरे ऑर्डर्स प्लेस होतील", value=False)
        if not confirm_live_trading:
            st.sidebar.warning("⚠️ वरील पुष्टीकरण टिक केल्याशिवाय कोणतेही लाईव्ह ऑर्डर्स जाणार नाहीत.")

# --- ७. मुख्य डॅशबोर्ड लॉजिक ---
if token_input.strip():
    raw_chain, status_msg = fetch_upstox_option_chain(token_input, symbol)
    
    if status_msg == "SUCCESS" and raw_chain:
        underlying_price = raw_chain[0].get("underlying_spot_price", 0) if raw_chain else 0
        step = 50 if symbol == "NIFTY" else 100
        atm_strike = round(underlying_price / step) * step if underlying_price > 0 else 0
        tab_dashboard, tab_positions, tab_orders, tab_performance = st.tabs(["📊 Dashboard", "💰 Positions", "📝 Orders", "📈 Performance"])

        with tab_positions:
            st.subheader("💰 Positions — Real-Time MTM P&L")
            pos_mode_choice = st.radio("दाखवा:", ["सर्व", "फक्त LIVE", "फक्त PAPER"], horizontal=True, key="pos_mode_filter")
            pos_mode_f = None if pos_mode_choice == "सर्व" else ("LIVE" if "LIVE" in pos_mode_choice else "PAPER")
            positions_df = get_live_positions_with_mtm(token_input, symbol, mode_filter=pos_mode_f)
            if positions_df.empty:
                st.info("सद्य कोणतीही उघडी पोझिशन नाही.")
            else:
                total_mtm = positions_df["MTM (Rs)"].dropna().sum()
                pcol1, pcol2, pcol3 = st.columns(3)
                with pcol1:
                    st.metric("एकूण पोझिशन्स", len(positions_df))
                with pcol2:
                    st.metric("एकूण MTM P&L", f"₹{total_mtm:,.0f}")
                with pcol3:
                    profitable = int((positions_df["MTM (Rs)"].dropna() > 0).sum())
                    st.metric("नफ्यात असलेल्या पोझिशन्स", f"{profitable}/{len(positions_df)}")

                def _style_mtm_positions(val):
                    if isinstance(val, (int, float)):
                        if val > 0:
                            return "color: #089981; font-weight: bold;"
                        elif val < 0:
                            return "color: #F23645; font-weight: bold;"
                    return ""

                styled_positions = positions_df.style.map(_style_mtm_positions, subset=["MTM (Rs)", "MTM (%)"])
                st.dataframe(styled_positions, width='stretch', height=350)
                st.caption("🔄 दर रनला आपोआप अपडेट होते — किंमती थेट Upstox च्या सद्य LTP वरून.")

        with tab_orders:
            with st.expander("🩺 System Diagnostics — रोज ट्रेडिंग सुरू करण्याआधी तपासा", expanded=False):
                if st.button("🔍 पूर्ण Diagnostics चालवा"):
                    with st.spinner("तपासत आहे..."):
                        diag = run_system_diagnostics(token_input, symbol)

                    st.caption(f"तपासलं: {diag['checked_at']}")

                    dcol1, dcol2 = st.columns(2)
                    with dcol1:
                        st.markdown(f"**Upstox Token:** {'✅ वैध' if diag['token_valid'] else '❌ अवैध / एरर'}")
                        if diag["proxy_configured"]:
                            st.markdown(f"**Static IP Proxy:** {'✅ जुळतो' if diag['proxy_ip_match'] else '❌ जुळत नाही'}")
                        else:
                            st.markdown("**Static IP Proxy:** ⚪ कॉन्फिगर केलेला नाही")
                        fresh = diag["data_freshness"]
                        if fresh.get("has_data"):
                            fresh_ok = fresh["minutes_ago"] < 60
                            st.markdown(f"**OI Data Freshness:** {'✅' if fresh_ok else '⚠️'} शेवटचा snapshot {fresh['minutes_ago']:.0f} मिनिटांपूर्वी")
                        else:
                            st.markdown("**OI Data Freshness:** ⚪ अजून कोणताही snapshot नाही")

                    with dcol2:
                        pdf_deps = diag["pdf_deps"]
                        st.markdown(f"**kaleido (चार्ट्ससाठी):** {'✅' if pdf_deps['kaleido'] else '❌ नाही'}")
                        st.markdown(f"**reportlab (PDF साठी):** {'✅' if pdf_deps['reportlab'] else '❌ नाही'}")
                        st.markdown(f"**Fonts (fonts/DejaVuSans.ttf):** {'✅' if pdf_deps['fonts_present'] else '❌ नाही'}")

                    db_health = diag["db_health"]
                    if db_health["status"] == "ok":
                        st.markdown("**Database Tables:**")
                        db_rows = [{"Table": t, "Exists": "✅" if info["exists"] else "❌", "Rows": info["rows"]} for t, info in db_health["tables"].items()]
                        st.dataframe(pd.DataFrame(db_rows), width="stretch", hide_index=True)
                    else:
                        st.error(f"❌ Database तपासणी अयशस्वी: {db_health.get('message')}")

                    all_ok = (
                        diag["token_valid"] and (diag["proxy_ip_match"] is not False)
                        and pdf_deps["kaleido"] and pdf_deps["reportlab"]
                        and db_health["status"] == "ok"
                    )
                    if all_ok:
                        st.success("✅ सिस्टीम ट्रेडिंगसाठी तयार दिसतंय.")
                    else:
                        st.warning("⚠️ वरील एक किंवा अधिक तपासण्यांमध्ये समस्या आढळली — ट्रेडिंग सुरू करण्याआधी बघा.")

            st.markdown("---")
            st.subheader("📝 Order Book")
            ord_mode_choice = st.radio("दाखवा:", ["सर्व", "फक्त LIVE", "फक्त PAPER"], horizontal=True, key="ord_mode_filter")
            ord_mode_f = None if ord_mode_choice == "सर्व" else ("LIVE" if "LIVE" in ord_mode_choice else "PAPER")
            orders_df = get_order_log(symbol, mode_filter=ord_mode_f, limit=200)
            if orders_df.empty:
                st.info("अजून कोणतेही ऑर्डर्स नाहीत.")
            else:
                st.dataframe(orders_df, width='stretch', height=400)
                st.caption(f"एकूण {len(orders_df)} ऑर्डर्स दाखवले (नवीनतम आधी) — Single, Basket, A1 Engine व SL/Target/EOD close या सर्वांच्या नोंदी.")

            st.markdown("---")
            with st.expander("🛡️ Data Safety & Broker Reconciliation"):
                st.markdown("##### 💾 Database Backup / Restore")
                st.caption(
                    "Streamlit Cloud चा storage ephemeral आहे — container restart/redeploy झाला तर हा DB (सर्व trade "
                    "history, OI history) मिटू शकतो. नियमितपणे (उदा. रोज ट्रेडिंगनंतर) backup डाऊनलोड करून ठेवा."
                )
                bcol1, bcol2 = st.columns(2)
                with bcol1:
                    backup_bytes = get_db_backup_bytes()
                    if backup_bytes:
                        st.download_button(
                            "📥 Download DB Backup", data=backup_bytes,
                            file_name=f"amw_a1_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.db",
                            mime="application/octet-stream",
                        )
                    else:
                        st.warning("Backup तयार करता आला नाही.")
                with bcol2:
                    restore_file = st.file_uploader("Backup वरून Restore करा", type=["db"], key="restore_uploader")
                    if restore_file is not None:
                        confirm_restore = st.checkbox("⚠️ मला समजते — यामुळे सद्य DB (आजचे trades सुद्धा) बदलले जातील", key="confirm_restore")
                        if st.button("🔄 Restore करा", disabled=not confirm_restore):
                            ok, msg = restore_db_from_bytes(restore_file.read())
                            if ok:
                                st.success(f"✅ {msg} — पेज रिफ्रेश करा.")
                            else:
                                st.error(f"❌ {msg}")

                st.markdown("---")
                st.markdown("##### 🔄 Broker Reconciliation (फक्त LIVE ट्रेड्ससाठी)")
                st.caption(
                    "स्थानिक DB मधील OPEN LIVE ट्रेड्सची तुलना Upstox कडील खऱ्या पोझिशन्सशी करणे — तुम्ही Upstox "
                    "app मधून manually एखादी पोझिशन बंद केली असेल, तर ती इथे लगेच दिसेल."
                )
                if st.button("🔍 Reconciliation Check चालवा"):
                    with st.spinner("Broker positions तपासत आहे..."):
                        recon_result = reconcile_positions(token_input, symbol)
                    if recon_result["status"] == "error":
                        st.error(f"❌ {recon_result['message']}")
                    else:
                        st.caption(f"तपासलं: {recon_result['checked_at']}")
                        if not recon_result["mismatches"] and not recon_result["unexplained_broker_positions"]:
                            st.success("✅ सर्व स्थानिक LIVE ट्रेड्स व Broker पोझिशन्स जुळतात — कोणतीही विसंगती नाही.")
                        if recon_result["mismatches"]:
                            st.error(f"🚨 {len(recon_result['mismatches'])} leg(s) स्थानिक DB मध्ये OPEN आहेत पण Broker कडे बंद झालेल्या दिसतायत:")
                            st.dataframe(pd.DataFrame(recon_result["mismatches"]), width='stretch')
                            st.caption("शक्य कारण: तुम्ही Upstox app मधून manually बंद केलं असेल. वरील Trade ID साठी स्थानिक स्टेटस मॅन्युअली अपडेट करावा लागेल.")
                        if recon_result["unexplained_broker_positions"]:
                            st.warning(f"ℹ️ Broker कडे {len(recon_result['unexplained_broker_positions'])} पोझिशन्स आहेत ज्या या app मध्ये ट्रॅक केलेल्या नाहीत (या NIFTY शीच संबंधित असतील असं नाही — स्वतः तपासा):")
                            st.dataframe(pd.DataFrame(recon_result["unexplained_broker_positions"]), width='stretch')

            with st.expander("☁️ NIFTY 20-Year History → Google Drive (Backtest साठी)"):
                st.caption(
                    "Upstox च्या V3 API नुसार Daily डेटा जानेवारी 2000 पासून उपलब्ध आहे — त्यामुळे जास्तीत जास्त "
                    "20 वर्षांचा (किंवा तितका जुना डेटा उपलब्ध असेल तितका) Daily NIFTY डेटा एकदा fetch करून "
                    "Google Drive वर CSV म्हणून साठवता येतो. **सेटअप आवश्यक**: Streamlit secrets मध्ये "
                    "`[gdrive]` अंतर्गत `service_account_json` व `folder_id` (आणि तो फोल्डर त्या service "
                    "account च्या ईमेलसोबत आधी शेअर केलेला असावा) — नसेल तर हे बटण स्पष्ट त्रुटी दाखवेल."
                )
                years_to_fetch = st.number_input("किती वर्षांचा डेटा (कमाल)", min_value=1, max_value=26, value=20, step=1, key="gdrive_years")
                if st.button("📥 Fetch करून Google Drive वर Save करा"):
                    progress_bar = st.progress(0.0)
                    status_text = st.empty()

                    def _progress_cb(frac, c_start, c_end):
                        progress_bar.progress(frac)
                        status_text.caption(f"फेच होत आहे: {c_start} → {c_end}")

                    with st.spinner("ऐतिहासिक डेटा फेच होत आहे — यास काही मिनिटं लागू शकतात..."):
                        hist_df = fetch_long_history(token_input, symbol, years=years_to_fetch, progress_callback=_progress_cb)

                    progress_bar.empty()
                    status_text.empty()

                    if hist_df.empty:
                        st.error("❌ कोणताही ऐतिहासिक डेटा मिळाला नाही.")
                    else:
                        st.success(f"✅ {len(hist_df):,} दैनिक candles मिळाले ({hist_df['timestamp'].min().date()} ते {hist_df['timestamp'].max().date()}).")
                        csv_bytes = hist_df.to_csv(index=False).encode("utf-8")
                        filename = f"{symbol}_daily_history_{datetime.date.today().strftime('%Y%m%d')}.csv"

                        with st.spinner("Google Drive वर अपलोड होत आहे..."):
                            ok, result = upload_to_google_drive(csv_bytes, filename, mime_type="text/csv")
                        if ok:
                            st.success(f"✅ Google Drive वर सेव्ह झालं: {result}")
                        else:
                            st.error(f"❌ Google Drive अपलोड अयशस्वी: {result}")
                            st.info("तरीही, खालून हा डेटा थेट डाऊनलोड करता येईल:")

                        st.download_button(
                            "📥 CSV थेट डाऊनलोड करा (backup)", data=csv_bytes, file_name=filename, mime="text/csv",
                        )

        with tab_performance:
            st.subheader("📈 Performance Analytics")
            perf_mode_choice = st.radio("दाखवा:", ["सर्व", "फक्त LIVE", "फक्त PAPER"], horizontal=True, key="perf_mode_filter")
            perf_mode_f = None if perf_mode_choice == "सर्व" else ("LIVE" if "LIVE" in perf_mode_choice else "PAPER")

            summary = get_performance_summary(symbol, mode_filter=perf_mode_f)
            if summary.get("total_trades", 0) == 0:
                st.info("अजून कोणतेही बंद झालेले ट्रेड्स नाहीत — Performance आकडे दिसण्यासाठी किमान एक ट्रेड बंद व्हायला हवा.")
            else:
                pcol1, pcol2, pcol3, pcol4 = st.columns(4)
                with pcol1:
                    st.metric("Total Trades", summary["total_trades"])
                with pcol2:
                    st.metric("Win Rate", f"{summary['win_rate']}%")
                with pcol3:
                    st.metric("Total P&L", f"₹{summary['total_pnl']:,.0f}")
                with pcol4:
                    pf_str = f"{summary['profit_factor']}" if summary["profit_factor"] is not None else "N/A"
                    st.metric("Profit Factor", pf_str)

                pcol5, pcol6, pcol7, pcol8 = st.columns(4)
                with pcol5:
                    st.metric("Avg P&L/Trade", f"₹{summary['avg_pnl']:,.0f}")
                with pcol6:
                    st.metric("Avg Win", f"₹{summary['avg_win']:,.0f}" if summary["avg_win"] is not None else "N/A")
                with pcol7:
                    st.metric("Avg Loss", f"₹{summary['avg_loss']:,.0f}" if summary["avg_loss"] is not None else "N/A")
                with pcol8:
                    st.metric("Best / Worst", f"₹{summary['best_trade']:,.0f} / ₹{summary['worst_trade']:,.0f}")

                st.markdown("##### 📉 Equity Curve (संचयी वास्तविक P&L)")
                curve_df = get_equity_curve_data(symbol, mode_filter=perf_mode_f)
                if not curve_df.empty:
                    eq_fig = go.Figure()
                    eq_fig.add_trace(go.Scatter(
                        x=curve_df["exit_time"], y=curve_df["cumulative_pnl"],
                        mode="lines+markers", line=dict(color="#2962FF", width=2),
                        fill="tozeroy", fillcolor="rgba(41,98,255,0.08)",
                    ))
                    eq_fig.update_layout(
                        template="plotly_dark", height=350, margin=dict(l=10, r=10, t=20, b=10),
                        paper_bgcolor="#131722", plot_bgcolor="#131722", yaxis_title="Cumulative P&L (₹)",
                    )
                    st.plotly_chart(eq_fig, width="stretch")
                else:
                    st.info("Equity Curve साठी पुरेसा डेटा नाही.")

                bcol1, bcol2 = st.columns(2)
                with bcol1:
                    st.markdown("##### 📊 Strategy नुसार")
                    by_strat = get_performance_by_group(symbol, "strategy", mode_filter=perf_mode_f)
                    st.dataframe(by_strat, width="stretch", hide_index=True) if not by_strat.empty else st.caption("डेटा नाही.")
                with bcol2:
                    st.markdown("##### ⏱️ Style नुसार (Intraday/Swing)")
                    by_style = get_performance_by_group(symbol, "trading_style", mode_filter=perf_mode_f)
                    st.dataframe(by_style, width="stretch", hide_index=True) if not by_style.empty else st.caption("डेटा नाही.")

                if perf_mode_f is None:
                    st.markdown("##### 📝 PAPER वि LIVE तुलना")
                    comp_rows = []
                    for label in ("LIVE", "PAPER"):
                        s = get_performance_summary(symbol, mode_filter=label)
                        if s.get("total_trades", 0) > 0:
                            comp_rows.append({"Mode": label, "Trades": s["total_trades"], "Win Rate %": s["win_rate"], "Total P&L": s["total_pnl"], "Avg P&L": s["avg_pnl"]})
                    if comp_rows:
                        st.dataframe(pd.DataFrame(comp_rows), width="stretch", hide_index=True)

            st.markdown("---")
            st.subheader("🔬 Signal Check (Risk:Reward आधारित — Options P&L नाही)")
            st.warning(
                "⚠️ **मर्यादा**: हे फक्त Direction Engine + Market Structure सिग्नलची ऐतिहासिक अचूकता तपासतं "
                "(walk-forward, no lookahead) — दिलेल्या SL% व Risk:Reward गुणोत्तरावरून प्रत्येक सिग्नलनंतर "
                "आधी Target लागतो की Stop-Loss, हे बघितलं जातं. प्रत्यक्ष credit spread च्या पैशांचा backtest "
                "**नाही** (जुन्या option premium चा डेटा Upstox कडून मिळत नाही), आणि यात OI-आधारित गेट्सही "
                "नाहीत (जुना OI डेटा फक्त तुम्ही app वापरायला सुरुवात केल्यापासूनच साठलाय)."
            )

            bt_style_tab1, bt_style_tab2 = st.tabs(["⚡ Intraday (15M)", "🌙 Swing (Daily)"])

            for bt_style_tab, bt_style_name, bt_interval, bt_max_days, bt_key_prefix in [
                (bt_style_tab1, "INTRADAY", "15minute", 180, "bti"),
                (bt_style_tab2, "SWING", "day", 3650, "bts"),
            ]:
                with bt_style_tab:
                    today_d = datetime.date.today()
                    default_from = today_d - datetime.timedelta(days=min(60, bt_max_days))
                    dcol1, dcol2 = st.columns(2)
                    with dcol1:
                        bt_from = st.date_input("पासून", value=default_from, max_value=today_d, key=f"{bt_key_prefix}_from")
                    with dcol2:
                        bt_to = st.date_input("पर्यंत", value=today_d, max_value=today_d, key=f"{bt_key_prefix}_to")

                    range_days = (bt_to - bt_from).days
                    if range_days <= 0:
                        st.error("'पर्यंत' ही तारीख 'पासून' नंतरची असावी.")
                    elif range_days > bt_max_days:
                        st.error(f"जास्तीत जास्त {bt_max_days} दिवसांची रेंज निवडता येईल (सध्या {range_days} दिवस निवडले आहेत).")
                    else:
                        rcol1, rcol2 = st.columns(2)
                        with rcol1:
                            bt_sl_pct = st.number_input("SL % (एंट्रीपासूनचं अंतर)", min_value=0.05, value=0.5, step=0.05, key=f"{bt_key_prefix}_sl")
                        with rcol2:
                            bt_rr = st.number_input("Risk:Reward गुणोत्तर", min_value=0.5, value=2.0, step=0.5, key=f"{bt_key_prefix}_rr")

                        if st.button(f"🔍 {range_days} दिवसांत किती सिग्नल्स आले ते तपासा", key=f"{bt_key_prefix}_run"):
                            with st.spinner(f"{bt_from} ते {bt_to} चा {bt_interval} डेटा फेच करून तपासत आहे..."):
                                bt_df_range = fetch_candles_date_range(token_input, symbol, bt_interval, bt_from, bt_to)
                                bt_result_range = run_signal_backtest_rr(
                                    bt_df_range, sl_pct=bt_sl_pct, rr_ratio=bt_rr, max_bars=None,
                                    max_hold_bars=50 if bt_style_name == "INTRADAY" else 20,
                                )
                            st.session_state[f"{bt_key_prefix}_df"] = bt_df_range
                            st.session_state[f"{bt_key_prefix}_result"] = bt_result_range
                            st.session_state[f"{bt_key_prefix}_meta"] = (bt_from, bt_to, bt_interval, bt_sl_pct, bt_rr)

                        if f"{bt_key_prefix}_result" in st.session_state:
                            r_df = st.session_state[f"{bt_key_prefix}_df"]
                            r_result = st.session_state[f"{bt_key_prefix}_result"]
                            r_from, r_to, r_interval, r_sl, r_rr = st.session_state[f"{bt_key_prefix}_meta"]

                            if r_result["total"] == 0:
                                st.info(f"📭 {r_from} ते {r_to} या कालावधीत ({r_interval}, {bt_style_name}) कोणतेही सिग्नल्स सापडले नाहीत.")
                                st.caption(
                                    "याचा अर्थ: या कालावधीत Break + Pullback + Retest ही सगळी परिस्थिती एकत्र कधीच जुळली नाही. "
                                    "जर सतत असं होत असेल, तर Direction Engine च्या गेट्समध्ये (उदा. tolerance_pct, "
                                    "lookback) बदल करण्याची गरज आहे का ते तपासावं लागेल."
                                )
                            else:
                                st.success(f"✅ {r_from} ते {r_to} या कालावधीत {r_result['total']} सिग्नल्स सापडले.")
                                mcol1, mcol2, mcol3, mcol4 = st.columns(4)
                                with mcol1:
                                    st.metric("एकूण सिग्नल्स", r_result["total"])
                                with mcol2:
                                    win_rate_str = f"{r_result['win_rate']}%" if r_result["win_rate"] is not None else "N/A"
                                    st.metric("Win Rate (Target vs SL)", win_rate_str)
                                with mcol3:
                                    st.metric("Target / SL", f"{r_result['target_count']} / {r_result['sl_count']}")
                                with mcol4:
                                    st.metric("अजून Open", r_result["open_count"])
                                st.dataframe(pd.DataFrame(r_result["signals"]), width="stretch", height=250)

                                if st.button("📄 Backtest PDF Report तयार करा", key=f"{bt_key_prefix}_pdf"):
                                    with st.spinner("PDF तयार होत आहे..."):
                                        bt_pdf_bytes = generate_backtest_report_pdf_rr(
                                            symbol, bt_style_name, r_interval, r_from, r_to, r_sl, r_rr, r_df, r_result,
                                        )
                                    bt_filename = f"A1_Backtest_{bt_style_name}_{symbol}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                                    st.download_button(
                                        "📥 Download Backtest PDF Report", data=bt_pdf_bytes,
                                        file_name=bt_filename, mime="application/pdf", key=f"{bt_key_prefix}_dl",
                                    )
                                    st.success("✅ रिपोर्ट तयार झाला — वरील बटणावर क्लिक करून डाऊनलोड करा.")

        with tab_dashboard:
            st.title(f"📈 Upstox Option Terminal ({symbol})")

            last_updated_ist = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).strftime("%H:%M:%S")
            col_live1, col_live2 = st.columns([1, 3])
            with col_live1:
                st.markdown(
                    f"""
                    <div style="background-color:#1e222d;border:1px solid #2a2e3d;border-radius:6px;padding:10px 14px;">
                        <div style="font-size:12px;color:#787b86;letter-spacing:0.5px;">
                            🟢 {symbol} 50 · LIVE DATA
                        </div>
                        <div style="font-size:26px;font-weight:bold;color:#d1d4dc;font-variant-numeric:tabular-nums;">
                            ₹{underlying_price:,.2f}
                        </div>
                        <div style="font-size:11px;color:#9598a1;">Last updated {last_updated_ist} IST</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # निवडलेल्या टाइमफ्रेमनुसार डेटा फेच करणे
            df_candles = fetch_candles(token_input, symbol, underlying_price, interval=timeframe_option)
        
            st.markdown("---")
            st.subheader(f"📊 {symbol} TradingView Style Chart ({timeframe_option})")

            # --- ट्रेडिंगव्यू प्रो-चार्ट (Price + MA, Volume, RSI) ---

            # मूव्हिंग अॅव्हरेजेस (TradingView वर नेहमी दिसतात तशा)
            df_candles["ema20"] = df_candles["close"].ewm(span=20, adjust=False).mean()
            df_candles["ema50"] = df_candles["close"].ewm(span=50, adjust=False).mean()

            # व्हॉल्यूम बार्सचा रंग कँडल दिशेनुसार (rgba वापरलं, 8-digit hex plotly मध्ये चालत नाही)
            vol_colors = np.where(
                df_candles["close"] >= df_candles["open"],
                "rgba(8,153,129,0.5)",
                "rgba(242,54,69,0.5)",
            )

            fig = make_subplots(
                rows=3, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.02,
                row_heights=[0.62, 0.16, 0.22],
                specs=[[{"secondary_y": False}], [{"secondary_y": False}], [{"secondary_y": False}]],
            )

            # १. मुख्य प्राईस ट्रेस — Candlestick किंवा Line (युजरच्या निवडीनुसार)
            if chart_type == "Candlestick":
                fig.add_trace(go.Candlestick(
                    x=df_candles["timestamp"],
                    open=df_candles["open"],
                    high=df_candles["high"],
                    low=df_candles["low"],
                    close=df_candles["close"],
                    name=symbol,
                    increasing_line_color="#089981",
                    decreasing_line_color="#F23645",
                    increasing_fillcolor="#089981",
                    decreasing_fillcolor="#F23645",
                    line_width=1,
                ), row=1, col=1)
            else:
                fig.add_trace(go.Scatter(
                    x=df_candles["timestamp"],
                    y=df_candles["close"],
                    mode="lines",
                    name=symbol,
                    line=dict(color="#2962FF", width=1.8),
                    fill="tozeroy",
                    fillcolor="rgba(41,98,255,0.08)",
                ), row=1, col=1)

            # EMA रेषा
            fig.add_trace(go.Scatter(
                x=df_candles["timestamp"], y=df_candles["ema20"],
                mode="lines", name="EMA 20",
                line=dict(color="#2962FF", width=1.3),
            ), row=1, col=1)
            fig.add_trace(go.Scatter(
                x=df_candles["timestamp"], y=df_candles["ema50"],
                mode="lines", name="EMA 50",
                line=dict(color="#FF6D00", width=1.3),
            ), row=1, col=1)

            # शेवटच्या क्लोजची डॉटेड लाईन (TradingView प्राईस लाईन)
            if not df_candles.empty:
                last_close = df_candles["close"].iloc[-1]
                last_color = "#089981" if last_close >= df_candles["open"].iloc[-1] else "#F23645"
                fig.add_hline(
                    y=last_close, line_dash="dot", line_color=last_color, line_width=1,
                    row=1, col=1,
                    annotation_text=f"{last_close:,.2f}",
                    annotation_position="right",
                    annotation_font_color="#131722",
                    annotation_font_size=12,
                    annotation_bgcolor=last_color,
                )

            # २. व्हॉल्यूम (Row 2)
            fig.add_trace(go.Bar(
                x=df_candles["timestamp"],
                y=df_candles["volume"],
                name="Volume",
                marker_color=vol_colors,
                marker_line_width=0,
            ), row=2, col=1)

            # ३. RSI इंडिकेटर (Row 3)
            fig.add_trace(go.Scatter(
                x=df_candles["timestamp"],
                y=df_candles["rsi"],
                mode="lines",
                name="RSI (14)",
                line=dict(color="#7e57c2", width=1.6),
            ), row=3, col=1)

            # RSI ओव्हरबॉट/ओव्हरसोल्ड झोन शेडिंग + रेषा
            fig.add_hrect(y0=70, y1=100, line_width=0, fillcolor="#F23645", opacity=0.06, row=3, col=1)
            fig.add_hrect(y0=0, y1=30, line_width=0, fillcolor="#089981", opacity=0.06, row=3, col=1)
            fig.add_hline(y=70, line_dash="dash", line_color="rgba(242,54,69,0.5)", line_width=1, row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="rgba(8,153,129,0.5)", line_width=1, row=3, col=1)
            fig.add_hline(y=50, line_dash="dot", line_color="#4b5563", line_width=1, row=3, col=1)
            fig.update_yaxes(range=[0, 100], row=3, col=1)

            # --- संपूर्ण TradingView-style लेआउट ---
            fig.update_layout(
                template="plotly_dark",
                height=800,
                xaxis_rangeslider_visible=False,
                paper_bgcolor="#131722",
                plot_bgcolor="#131722",
                font=dict(family="Trebuchet MS, Arial, sans-serif", color="#d1d4dc", size=12),
                margin=dict(l=10, r=60, t=70, b=10),
                legend=dict(
                    orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0,
                    bgcolor="rgba(0,0,0,0)", font=dict(size=11),
                ),
                dragmode="pan",
                hovermode="x unified",
                hoverlabel=dict(bgcolor="#1e222d", font_size=12, font_family="Trebuchet MS"),
                uirevision="keep_zoom",
                annotations=[dict(
                    text=f"{symbol} · {timeframe_option}",
                    xref="paper", yref="paper",
                    x=0.01, y=0.985, showarrow=False,
                    font=dict(size=26, color="#2a2e3d"),
                    xanchor="left",
                )],
            )

            # --- TradingView स्टाईल OHLC रीडआउट (शेवटच्या कँडलचा O/H/L/C व % बदल, वर-डावीकडे) ---
            if not df_candles.empty:
                last_row = df_candles.iloc[-1]
                prev_close = (
                    df_candles["close"].iloc[-2] if len(df_candles) > 1 else last_row["open"]
                )
                chg = last_row["close"] - prev_close
                chg_pct = (chg / prev_close * 100) if prev_close else 0.0
                ohlc_color = "#089981" if chg >= 0 else "#F23645"
                ohlc_text = (
                    f"O <span style='color:#d1d4dc'>{last_row['open']:,.2f}</span>  "
                    f"H <span style='color:#d1d4dc'>{last_row['high']:,.2f}</span>  "
                    f"L <span style='color:#d1d4dc'>{last_row['low']:,.2f}</span>  "
                    f"C <span style='color:{ohlc_color}'>{last_row['close']:,.2f}</span>  "
                    f"<span style='color:{ohlc_color}'>{chg:+,.2f} ({chg_pct:+.2f}%)</span>"
                )
                fig.add_annotation(
                    text=ohlc_text,
                    xref="paper", yref="paper",
                    x=0.01, y=0.965, showarrow=False,
                    font=dict(size=13, color="#787b86", family="Trebuchet MS, Arial, sans-serif"),
                    xanchor="left", yanchor="top",
                    align="left",
                )

            # --- नॉन-ट्रेडिंग गॅप्स (वीकएंड + मार्केट बंद तास) अक्षातून काढणे ---
            # हेच स्क्रोल/झूम अडखळण्याचं मुख्य कारण असतं — गॅप्समुळे कँडल्स एका कोपऱ्यात दाटतात
            rangebreaks = [dict(bounds=["sat", "mon"])]  # शनिवार-रविवार वगळणे
            if timeframe_option != "day":
                # बाजार बंद तास वगळणे (संध्या. ३:३० नंतर ते सकाळी ९:१५ आधी)
                rangebreaks.append(dict(bounds=[15.5, 9.25], pattern="hour"))

            # क्रॉसहेअर + ग्रिड सर्व rows साठी
            fig.update_xaxes(
                showgrid=True,
                gridwidth=1,
                gridcolor="#1e222d",
                zeroline=False,
                rangeslider=dict(visible=False),
                fixedrange=False,
                showspikes=True,
                spikemode="across",
                spikesnap="cursor",
                spikecolor="#758696",
                spikethickness=1,
                spikedash="solid",
                rangebreaks=rangebreaks,
            )

            # --- TradingView स्टाईल क्विक-झूम बटणे (1D/5D/1M/... सर्वात वरच्या subplot वर) ---
            if timeframe_option == "day":
                selector_buttons = [
                    dict(count=1, label="1M", step="month", stepmode="backward"),
                    dict(count=3, label="3M", step="month", stepmode="backward"),
                    dict(count=6, label="6M", step="month", stepmode="backward"),
                    dict(count=1, label="YTD", step="year", stepmode="todate"),
                    dict(count=1, label="1Y", step="year", stepmode="backward"),
                    dict(step="all", label="All"),
                ]
            else:
                selector_buttons = [
                    dict(count=1, label="1D", step="day", stepmode="backward"),
                    dict(count=5, label="5D", step="day", stepmode="backward"),
                    dict(count=1, label="1M", step="month", stepmode="backward"),
                    dict(count=3, label="3M", step="month", stepmode="backward"),
                    dict(count=6, label="6M", step="month", stepmode="backward"),
                    dict(step="all", label="All"),
                ]

            fig.update_xaxes(
                row=1, col=1,
                rangeselector=dict(
                    buttons=selector_buttons,
                    bgcolor="#1e222d",
                    activecolor="#2962FF",
                    bordercolor="#2a2e3d",
                    borderwidth=1,
                    font=dict(color="#d1d4dc", size=11),
                    x=0.99, xanchor="right",
                    y=1.09, yanchor="top",
                ),
            )
            fig.update_yaxes(
                showgrid=True,
                gridwidth=1,
                gridcolor="#1e222d",
                side="right",
                zeroline=False,
                fixedrange=False,
                showspikes=True,
                spikemode="across",
                spikesnap="cursor",
                spikecolor="#758696",
                spikethickness=1,
                tickformat=",.2f",
            )
            # व्हॉल्यूम आणि RSI axes ना कमी दशांश स्थळे
            fig.update_yaxes(tickformat=",.0f", row=2, col=1)
            fig.update_yaxes(tickformat=",.0f", row=3, col=1)

            # --- डीफॉल्ट झूम: सुरुवातीला अलीकडचेच candles दिसावेत (नाहीतर ९० दिवसांचा डेटा दाटीवाटीने दिसतो) ---
            if not df_candles.empty:
                visible_candles = {"1minute": 600, "30minute": 480, "day": 365}.get(timeframe_option, 120)
                if len(df_candles) > visible_candles:
                    start_view = df_candles["timestamp"].iloc[-visible_candles]
                    end_view = df_candles["timestamp"].iloc[-1]
                    fig.update_xaxes(range=[start_view, end_view])

            # X-axis फक्त सर्वात खालच्या subplot वर लेबल दाखवा
            fig.update_xaxes(showticklabels=False, row=1, col=1)
            fig.update_xaxes(showticklabels=False, row=2, col=1)
            fig.update_xaxes(showticklabels=True, row=3, col=1)

            # --- Price Action Overlays: Support/Resistance + Trendlines + Swing High/Low ---
            # टाईमफ्रेम (sidebar मधून) बदलल्यास df_candles आपोआप बदलतो, त्यामुळे हे overlays दर वेळी
            # त्याच नव्या टाईमफ्रेमच्या डेटावरून पुन्हा काढले जातात — वेगळी बटणं/कॅशिंग लागत नाही.
            chart_sr_levels, chart_trendline_support, chart_trendline_resistance = add_price_action_overlays(
                fig, df_candles, row=1, col=1
            )

            config = {
                "scrollZoom": True,
                "displaylogo": False,
                "modeBarButtonsToRemove": ["lasso2d", "select2d"],
            }
            st.plotly_chart(fig, width='stretch', config=config)

            with st.expander("📖 Chart Description (Price Action)", expanded=False):
                st.markdown(describe_price_action(chart_sr_levels, chart_trendline_support, chart_trendline_resistance))
                st.caption(
                    "हिरवी टिंब-रेषा = Support, लाल टिंब-रेषा = Resistance (कंसात किती वेळा टेस्ट झाला ते). "
                    "कलर्ड सलग रेषा = Trendline (हिरवी=अजून कायम, लाल=तुटलेली). ▲/▼ मार्कर्स = Swing Low/High."
                )

            # =========================================================
            # ७.५ DIRECTION ENGINE — Intraday/Swing style नुसार टाईमफ्रेम बदलणारे → BULLISH / BEARISH
            # (मुख्य चार्टच्या टाईमफ्रेम निवडीपासून स्वतंत्र; Signal लॉजिक तेच पण टाईमफ्रेम style-driven)
            # =========================================================
            st.markdown("---")
            tf_cfg = TIMEFRAME_CONFIG[trading_style]
            structure_interval, structure_tf_label = tf_cfg["structure"]
            rsi_interval, rsi_tf_label = tf_cfg["rsi"]
            confirm_interval, confirm_tf_label = tf_cfg["confirm"]
            st.subheader(f"🧭 Direction Engine ({trading_style}) — Supertrend {structure_tf_label} + RSI-14 {rsi_tf_label}")

            df_structure_tf = fetch_timeframe_df(token_input, symbol, underlying_price, structure_interval)
            st_line, st_dir = calculate_supertrend(df_structure_tf, period=10, multiplier=3)

            df_rsi_tf = df_structure_tf if rsi_interval == structure_interval else fetch_timeframe_df(
                token_input, symbol, underlying_price, rsi_interval
            )
            rsi_series = calculate_rsi(df_rsi_tf, period=14) if not df_rsi_tf.empty else pd.Series(dtype=float)

            # df_1h पुढे चार्ट्स/रिपोर्टसाठी नेहमी लागतो (Style सेटिंग्जपासून स्वतंत्र) — आधीच fetch झाला असल्यास तोच वापरणे
            if structure_interval == "1hour":
                df_1h = df_structure_tf
            elif rsi_interval == "1hour":
                df_1h = df_rsi_tf
            else:
                df_1h = resample_to_1h(fetch_candles(token_input, symbol, underlying_price, interval="30minute"))

            supertrend_ok = len(st_dir) > 0
            rsi_ok = len(rsi_series) > 0

            if supertrend_ok and rsi_ok:
                last_st_dir = int(st_dir.iloc[-1])          # 1 = up, -1 = down
                last_st_val = float(st_line.iloc[-1])
                last_rsi = float(rsi_series.iloc[-1])

                st_label = "🟢 UP" if last_st_dir == 1 else "🔴 DOWN"

                # Direction Engine combine logic: Supertrend दिशा + RSI पातळी (टाईमफ्रेम्स style नुसार बदलतात)
                if last_st_dir == 1 and last_rsi > 50:
                    direction_final = "BULLISH"
                    direction_color = "#089981"
                elif last_st_dir == -1 and last_rsi < 50:
                    direction_final = "BEARISH"
                    direction_color = "#F23645"
                else:
                    direction_final = "NEUTRAL / MIXED"
                    direction_color = "#d68a00"

                dcol1, dcol2, dcol3 = st.columns(3)
                with dcol1:
                    st.metric(f"Supertrend ({structure_tf_label})", st_label, f"Level: {last_st_val:,.2f}")
                with dcol2:
                    rsi_zone = "Overbought" if last_rsi >= 70 else ("Oversold" if last_rsi <= 30 else "Neutral zone")
                    st.metric(f"RSI-14 ({rsi_tf_label})", f"{last_rsi:.1f}", rsi_zone)
                with dcol3:
                    st.markdown(
                        f"""
                        <div style="background-color:#1e222d;border:1px solid {direction_color};border-radius:6px;
                                    padding:14px;text-align:center;">
                            <div style="font-size:12px;color:#787b86;">DIRECTION ENGINE OUTPUT</div>
                            <div style="font-size:22px;font-weight:bold;color:{direction_color};">{direction_final}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info(f"Direction Engine साठी पुरेसा {structure_tf_label} / {rsi_tf_label} डेटा अजून उपलब्ध नाही (मार्केट सुरू झाल्यावर किंवा काही मिनिटांनी पुन्हा तपासा).")

            st.caption(
                f"Style: **{trading_style}** — Structure/Break/Pullback/Retest: {structure_tf_label} · "
                f"RSI Momentum/Divergence: {rsi_tf_label} · अंतिम पुष्टीकरण: {confirm_tf_label}. "
                "पूर्ण पाईपलाईन खाली 'A1 Signal Engine' सेक्शनमध्ये दाखवली आहे."
            )

            # --- डेटाबेस बेसलाइनवरून OI Change कॅल्क्युलेट करणे ---
            today_str = datetime.date.today().strftime("%Y-%m-%d")
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
        
            chain_data = []
            for item in raw_chain:
                strike = item.get("strike_price", 0)
                if (atm_strike - 6 * step) <= strike <= (atm_strike + 6 * step):
                    call_opt = item.get("call_options", {}) or {}
                    put_opt = item.get("put_options", {}) or {}
                
                    ce_mkt = call_opt.get("market_data", {}) or {}
                    pe_mkt = put_opt.get("market_data", {}) or {}
                
                    ce_oi = int(ce_mkt.get("oi") or 0)
                    pe_oi = int(pe_mkt.get("oi") or 0)
                    ce_ltp = float(ce_mkt.get("ltp") or 0.0)
                    pe_ltp = float(pe_mkt.get("ltp") or 0.0)
                
                    cursor.execute(
                        "SELECT initial_ce_oi, initial_pe_oi FROM day_baseline_oi WHERE symbol=? AND strike=? AND trade_date=?",
                        (symbol, strike, today_str)
                    )
                    row = cursor.fetchone()
                
                    if row:
                        init_ce, init_pe = row
                        if init_ce == 0 and ce_oi > 0:
                            cursor.execute(
                                "UPDATE day_baseline_oi SET initial_ce_oi=?, initial_pe_oi=? WHERE symbol=? AND strike=? AND trade_date=?",
                                (ce_oi, pe_oi, symbol, strike, today_str)
                            )
                            conn.commit()
                            init_ce, init_pe = ce_oi, pe_oi
                    else:
                        init_ce, init_pe = ce_oi, pe_oi
                        cursor.execute(
                            "INSERT OR REPLACE INTO day_baseline_oi (symbol, strike, trade_date, initial_ce_oi, initial_pe_oi) VALUES (?, ?, ?, ?, ?)",
                            (symbol, strike, today_str, init_ce, init_pe)
                        )
                        conn.commit()
                
                    ce_chg = ce_oi - init_ce
                    pe_chg = pe_oi - init_pe
                    diff = pe_chg - ce_chg
                
                    dom = "🟢 Bulls" if diff > 0 else ("🔴 Bears" if diff < 0 else "⚪ Neutral")
                    strike_label = f"➡️ {strike} (ATM)" if strike == atm_strike else str(strike)
                
                    chain_data.append({
                        "CE Chg OI": ce_chg,
                        "CE Total OI": ce_oi,
                        "CE LTP": ce_ltp,
                        "Strike Price": strike_label,
                        "PE LTP": pe_ltp,
                        "PE Total OI": pe_oi,
                        "PE Chg OI": pe_chg,
                        "Net Diff": diff,
                        "Dominance": dom,
                    })
                
            conn.close()
        
            df = pd.DataFrame(chain_data)
        
            st.markdown("---")
            st.subheader("📋 Option Chain & Calculated Change in OI Table")
        
            def style_option_chain(val):
                color = ""
                if isinstance(val, (int, float)):
                    if val > 0:
                        color = "color: #089981; font-weight: bold; font-size: 16px;"
                    elif val < 0:
                        color = "color: #F23645; font-weight: bold; font-size: 16px;"
                return color

            styled_df = df.style.map(style_option_chain, subset=["CE Chg OI", "PE Chg OI", "Net Diff"]) \
                                .set_properties(**{'font-size': '16px', 'font-weight': 'bold'})
        
            # क्लिक-टू-ट्रेड: टेबलमधील कोणतीही row निवडल्यास तो strike खाली Manual Trading Panel मध्ये आपोआप भरला जातो.
            # जुन्या Streamlit व्हर्जनमध्ये on_select उपलब्ध नसल्यास साध्या टेबलवर आपोआप fallback होतो.
            try:
                chain_select_event = st.dataframe(
                    styled_df, width='stretch', height=500,
                    on_select="rerun", selection_mode="single-row", key="chain_table_select",
                )
                selected_rows = chain_select_event.get("selection", {}).get("rows", []) if chain_select_event else []
                if selected_rows:
                    sel_idx = selected_rows[0]
                    sel_strike_label = df.iloc[sel_idx]["Strike Price"]
                    _m = re.search(r"(\d+(?:\.\d+)?)", str(sel_strike_label))
                    if _m:
                        st.session_state["clicked_strike_from_chain"] = float(_m.group(1))
                        st.success(f"✅ निवडलेला Strike: {st.session_state['clicked_strike_from_chain']:.0f} — खाली Manual Trading Panel मध्ये आपोआप भरला.")
            except TypeError:
                st.dataframe(styled_df, width='stretch', height=500)

            # =========================================================
            # ७.४ Static IP Proxy Diagnostics — UDAPI1154 (Static IP) सेटअप तपासण्यासाठी
            # =========================================================
            st.markdown("---")
            with st.expander("🔌 Static IP Proxy Diagnostics (UDAPI1154 त्रुटीसाठी)"):
                st.caption(
                    "Upstox ला ऑर्डर-प्लेसमेंटसाठी नोंदणीकृत Static IP लागतो. खाली तपासा की तुमचा Proxy "
                    "प्रत्यक्षात कोणता IP दाखवतोय, आणि तो Upstox कडे नोंदवलेल्या IP शी जुळतो का."
                )
                configured_proxy_url = get_static_ip_proxy_url()
                if not configured_proxy_url:
                    st.warning(
                        "कोणताही Proxy कॉन्फिगर केलेला नाही. `.streamlit/secrets.toml` मध्ये खालीलप्रमाणे जोडा:\n\n"
                        "```toml\n[proxy]\nurl = \"http://username:password@static.quotaguard.com:9293\"\n```"
                    )
                else:
                    st.success("Proxy कॉन्फिगर केलेला आढळला (secrets.toml मध्ये).")

                if st.button("🔍 Static IP सेटअप तपासा"):
                    with st.spinner("तपासत आहे..."):
                        registered = get_registered_static_ips(token_input) if token_input.strip() else None
                        egress_ip = check_proxy_egress_ip(configured_proxy_url) if configured_proxy_url else None

                    dcol1, dcol2 = st.columns(2)
                    with dcol1:
                        st.markdown("**Upstox कडे नोंदवलेले IPs:**")
                        if registered:
                            st.write(f"Primary: `{registered.get('primary_ip', '—')}`")
                            st.write(f"Secondary: `{registered.get('secondary_ip', '—')}`")
                        else:
                            st.write("मिळाले नाहीत (टोकन तपासा).")
                    with dcol2:
                        st.markdown("**Proxy चा सध्याचा Egress IP:**")
                        if egress_ip:
                            st.write(f"`{egress_ip}`")
                        else:
                            st.write("Proxy कॉन्फिगर नाही किंवा अनुपलब्ध.")

                    if registered and egress_ip:
                        registered_ips = {registered.get("primary_ip"), registered.get("secondary_ip")}
                        if egress_ip in registered_ips:
                            st.success("✅ जुळते! Proxy चा IP Upstox कडे नोंदवलेला आहे — ऑर्डर्स जायला हव्यात.")
                        else:
                            st.error(
                                f"❌ जुळत नाही — Proxy चा IP (`{egress_ip}`) Upstox कडे नोंदवलेला नाही. "
                                "हा IP Upstox च्या Developer Console मध्ये (My Apps → Static IP) नोंदवा "
                                "(आठवड्यातून एकदाच बदलता येतो)."
                            )

            # =========================================================
            # ७.५ Manual Trading Panel — Option Chain मधून थेट ऑर्डर + Basket Orders
            # (place_multi_leg_order हेच आधीच वापरलेले व verified Upstox Multi Order API वापरते)
            # =========================================================
            st.markdown("---")
            st.subheader("🖐️ Manual Trading Panel")
            st.caption(
                "वरील Option Chain मधून कोणताही strike/CE/PE निवडून थेट ऑर्डर द्या, किंवा अनेक legs Basket मध्ये "
                "जमा करून एकत्र प्लेस करा. Order Types: MARKET, LIMIT, SL, SL-M. लाईव्ह प्लेसमेंटसाठी साईडबारमधील "
                "'ENABLE LIVE TRADING' + पुष्टीकरण दोन्ही आवश्यक आहेत."
            )

            if "order_basket" not in st.session_state:
                st.session_state.order_basket = []

            available_strikes = sorted({item.get("strike_price") for item in raw_chain if item.get("strike_price") is not None})

            if not available_strikes:
                st.warning("Option chain मधून strikes उपलब्ध नाहीत.")
            else:
                mtc1, mtc2, mtc3, mtc4 = st.columns(4)
                with mtc1:
                    default_strike = st.session_state.get("clicked_strike_from_chain")
                    if default_strike is not None and default_strike in available_strikes:
                        default_idx = available_strikes.index(default_strike)
                    elif atm_strike in available_strikes:
                        default_idx = available_strikes.index(atm_strike)
                    else:
                        default_idx = 0
                    manual_strike = st.selectbox("Strike", available_strikes, index=default_idx, key="manual_strike")
                with mtc2:
                    manual_side = st.selectbox("Option", ["CE", "PE"], key="manual_side")
                with mtc3:
                    manual_txn = st.selectbox("Action", ["BUY", "SELL"], key="manual_txn")
                with mtc4:
                    manual_order_type = st.selectbox("Order Type", ["MARKET", "LIMIT", "SL", "SL-M"], key="manual_order_type")

                mtc5, mtc6, mtc7 = st.columns(3)
                with mtc5:
                    manual_lots = st.number_input("Lots", min_value=1, value=1, step=1, key="manual_lots")
                with mtc6:
                    manual_price = st.number_input(
                        "Price (LIMIT / SL साठी आवश्यक)", min_value=0.0, value=0.0, step=0.05,
                        key="manual_price", disabled=manual_order_type not in ("LIMIT", "SL"),
                    )
                with mtc7:
                    manual_trigger = st.number_input(
                        "Trigger Price (SL / SL-M साठी आवश्यक)", min_value=0.0, value=0.0, step=0.05,
                        key="manual_trigger", disabled=manual_order_type not in ("SL", "SL-M"),
                    )

                side_key = "call_options" if manual_side == "CE" else "put_options"
                manual_lookup = _pop_lookup(raw_chain, side_key, manual_strike)

                if not manual_lookup or not manual_lookup.get("instrument_key"):
                    st.warning("या strike/option साठी instrument सापडला नाही.")
                else:
                    ltp_display = f"₹{manual_lookup['ltp']:.2f}" if manual_lookup.get("ltp") is not None else "अनुपलब्ध"
                    st.caption(
                        f"LTP: {ltp_display} · Instrument: {manual_lookup['instrument_key']} · "
                        f"Qty: {manual_lots * lot_size} ({manual_lots} lot × {lot_size})"
                    )

                    order_valid = True
                    if manual_order_type in ("LIMIT", "SL") and manual_price <= 0:
                        st.error("LIMIT / SL ऑर्डरसाठी Price > 0 असणे आवश्यक आहे.")
                        order_valid = False
                    if manual_order_type in ("SL", "SL-M") and manual_trigger <= 0:
                        st.error("SL / SL-M ऑर्डरसाठी Trigger Price > 0 असणे आवश्यक आहे.")
                        order_valid = False

                    bcol1, bcol2 = st.columns(2)
                    with bcol1:
                        if st.button("➕ Basket मध्ये जोडा", disabled=not order_valid):
                            st.session_state.order_basket.append({
                                "Strike": manual_strike, "Option": manual_side, "Action": manual_txn,
                                "Order Type": manual_order_type, "Lots": manual_lots,
                                "Price": manual_price if manual_order_type in ("LIMIT", "SL") else 0,
                                "Trigger": manual_trigger if manual_order_type in ("SL", "SL-M") else 0,
                                "instrument_key": manual_lookup["instrument_key"],
                            })
                            st.success("Basket मध्ये leg जोडला गेला.")
                            st.rerun()
                    with bcol2:
                        single_btn_label = "⚡ आत्ताच Single Order प्लेस करा (PAPER)" if trading_mode == "PAPER" else "⚡ आत्ताच Single Order प्लेस करा (LIVE)"
                        if st.button(single_btn_label, disabled=not order_valid):
                            if not (enable_live_trading and confirm_live_trading):
                                st.error("साईडबारमध्ये 'ENABLE LIVE TRADING' + पुष्टीकरण दोन्ही आधी टिक करा.")
                            else:
                                order = {
                                    "quantity": manual_lots * lot_size, "product": product_type, "validity": "DAY",
                                    "price": manual_price if manual_order_type in ("LIMIT", "SL") else 0,
                                    "tag": "MANUAL", "instrument_token": manual_lookup["instrument_key"],
                                    "order_type": manual_order_type, "transaction_type": manual_txn,
                                    "disclosed_quantity": 0,
                                    "trigger_price": manual_trigger if manual_order_type in ("SL", "SL-M") else 0,
                                    "is_amo": False,
                                }
                                status_code, resp = execute_order_leg_set(token_input, [order], trading_mode)
                                if status_code == 200 and resp.get("status") == "success":
                                    order_ids = resp.get("data", {}).get("order_ids", [])
                                    manual_trade_id = f"MANUAL_{int(time.time())}_{uuid.uuid4().hex[:6]}"
                                    log_orders_batch(order_ids, manual_trade_id, symbol, trading_mode, [order], status="COMPLETE")
                                    tag = "📝 PAPER" if trading_mode == "PAPER" else "✅"
                                    st.success(f"{tag} ऑर्डर प्लेस झाला — Order ID: {order_ids}")
                                else:
                                    st.error(f"❌ ऑर्डर अयशस्वी: {resp}")

            if st.session_state.order_basket:
                st.markdown("##### 🧺 सद्य Basket")
                basket_df = pd.DataFrame(st.session_state.order_basket).drop(columns=["instrument_key"])
                st.dataframe(basket_df, width='stretch')

                remove_idx = st.selectbox(
                    "काढून टाकण्यासाठी leg निवडा (ऐच्छिक)",
                    options=list(range(len(st.session_state.order_basket))),
                    format_func=lambda i: (
                        f"{i+1}. {st.session_state.order_basket[i]['Action']} "
                        f"{st.session_state.order_basket[i]['Strike']} {st.session_state.order_basket[i]['Option']} "
                        f"({st.session_state.order_basket[i]['Order Type']})"
                    ),
                    key="remove_idx",
                )
                rcol1, rcol2, rcol3 = st.columns(3)
                with rcol1:
                    if st.button("🗑️ ही Leg काढा"):
                        st.session_state.order_basket.pop(remove_idx)
                        st.rerun()
                with rcol2:
                    if st.button("🧹 संपूर्ण Basket रिकामी करा"):
                        st.session_state.order_basket = []
                        st.rerun()
                with rcol3:
                    basket_btn_label = "🚀 संपूर्ण Basket प्लेस करा (PAPER)" if trading_mode == "PAPER" else "🚀 संपूर्ण Basket प्लेस करा (LIVE)"
                    if st.button(basket_btn_label):
                        if not (enable_live_trading and confirm_live_trading):
                            st.error("साईडबारमध्ये 'ENABLE LIVE TRADING' + पुष्टीकरण दोन्ही आधी टिक करा.")
                        else:
                            basket_orders = [
                                {
                                    "quantity": leg["Lots"] * lot_size, "product": product_type, "validity": "DAY",
                                    "price": leg["Price"], "tag": "BASKET", "instrument_token": leg["instrument_key"],
                                    "order_type": leg["Order Type"], "transaction_type": leg["Action"],
                                    "disclosed_quantity": 0, "trigger_price": leg["Trigger"], "is_amo": False,
                                }
                                for leg in st.session_state.order_basket
                            ]
                            status_code, resp = execute_order_leg_set(token_input, basket_orders, trading_mode)
                            if status_code == 200 and resp.get("status") == "success":
                                order_ids = resp.get("data", {}).get("order_ids", [])
                                basket_trade_id = f"BASKET_{int(time.time())}_{uuid.uuid4().hex[:6]}"
                                log_orders_batch(order_ids, basket_trade_id, symbol, trading_mode, basket_orders, status="COMPLETE")
                                tag = "📝 PAPER" if trading_mode == "PAPER" else "✅"
                                st.success(f"{tag} Basket प्लेस झाला — Order IDs: {order_ids}")
                                st.session_state.order_basket = []
                            else:
                                st.error(f"❌ Basket अयशस्वी: {resp}")
            else:
                st.caption("सद्य Basket रिकामी आहे.")

            # =========================================================
            # ८. Put-Call OI Diff Tracker — दर १० मिनिटांनी snapshot (Bullish/Bearish)
            #    Strike range: existing option chain टेबलप्रमाणेच ATM ± 6 (एकूण १३ strikes)
            # =========================================================
            st.markdown("---")
            st.subheader("🧭 Nifty OI Put-Call Diff Tracker (ATM ±6 strikes · दर 10 मिनिटांनी)")

            total_call_oi = int(df["CE Total OI"].sum()) if not df.empty else 0
            total_put_oi = int(df["PE Total OI"].sum()) if not df.empty else 0
            current_diff = total_put_oi - total_call_oi

            now_dt = datetime.datetime.now()
            # खालच्या १० मिनिटांच्या स्लॉटवर राऊंड करणे (उदा. 13:47 -> 13:40)
            snapshot_minute = (now_dt.minute // 10) * 10
            snapshot_time = now_dt.replace(minute=snapshot_minute, second=0, microsecond=0).strftime("%H:%M")

            conn3 = sqlite3.connect(DB_PATH)
            cur3 = conn3.cursor()

            # आधीचा (या क्षणापर्यंतचा सर्वात अलीकडचा) snapshot घेणे, ΔDiff साठी
            cur3.execute(
                """SELECT diff FROM oi_diff_snapshots
                   WHERE symbol=? AND trade_date=? AND snapshot_time < ?
                   ORDER BY snapshot_time DESC LIMIT 1""",
                (symbol, today_str, snapshot_time)
            )
            prev_row = cur3.fetchone()
            prev_diff = prev_row[0] if prev_row else None
            delta_diff = (current_diff - prev_diff) if prev_diff is not None else 0

            # सिग्नल लॉजिक: Diff ची पातळी (level) + ΔDiff ची गती (momentum) दोन्ही बघून
            if current_diff > 0 and delta_diff > 0:
                oi_signal = "🟢 BULLISH"
            elif current_diff < 0 and delta_diff < 0:
                oi_signal = "🔴 BEARISH"
            elif current_diff > 0 and delta_diff <= 0:
                oi_signal = "🟡 BULLISH (Weakening)"
            elif current_diff < 0 and delta_diff >= 0:
                oi_signal = "🟠 BEARISH (Weakening)"
            else:
                oi_signal = "⚪ NEUTRAL"

            # या १० मिनिटांच्या स्लॉटसाठी snapshot फक्त एकदाच रेकॉर्ड करणे (त्या स्लॉटमधला पहिला पोल टिकतो)
            cur3.execute(
                """INSERT OR IGNORE INTO oi_diff_snapshots
                   (symbol, trade_date, snapshot_time, total_call_oi, total_put_oi, diff, delta_diff, signal, underlying_price)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (symbol, today_str, snapshot_time, total_call_oi, total_put_oi, current_diff, delta_diff, oi_signal, underlying_price)
            )
            conn3.commit()

            # आजच्या दिवसाचा संपूर्ण इतिहास दाखवणे (अलीकडचा वेळ सर्वात वर, स्क्रीनशॉटसारखे)
            hist_df = pd.read_sql_query(
                """SELECT snapshot_time AS Time, total_call_oi AS "Total Call OI",
                          total_put_oi AS "Total Put OI", diff AS Diff,
                          delta_diff AS "Δ Diff", signal AS Signal
                   FROM oi_diff_snapshots
                   WHERE symbol=? AND trade_date=?
                   ORDER BY snapshot_time DESC""",
                conn3, params=(symbol, today_str)
            )
            conn3.close()

            def style_oi_numeric(val):
                if isinstance(val, (int, float)):
                    if val > 0:
                        return "color: #089981; font-weight: bold;"
                    elif val < 0:
                        return "color: #F23645; font-weight: bold;"
                return ""

            def style_oi_signal(val):
                s = str(val)
                if "BULLISH" in s and "Weak" not in s:
                    return "color: #089981; font-weight: bold;"      # पूर्ण BULLISH → हिरवा
                if "BEARISH" in s and "Weak" not in s:
                    return "color: #F23645; font-weight: bold;"      # पूर्ण BEARISH → लाल
                if "BULLISH" in s and "Weakening" in s:
                    return "color: #F23645; font-weight: bold;"      # Bullish कमजोर होतोय → उलट (लाल) रंग, बेअरिशकडे झुकण्याचा इशारा
                if "BEARISH" in s and "Weakening" in s:
                    return "color: #089981; font-weight: bold;"      # Bearish कमजोर होतोय → उलट (हिरवा) रंग, बुलिशकडे झुकण्याचा इशारा
                return "color: #9598a1; font-weight: bold;"

            styled_hist = hist_df.style.map(style_oi_numeric, subset=["Diff", "Δ Diff"]) \
                                        .map(style_oi_signal, subset=["Signal"]) \
                                        .set_properties(**{'font-size': '15px', 'font-weight': 'bold'})

            st.dataframe(styled_hist, width='stretch', height=450)

            st.caption(
                "**लॉजिक सोपं करून:** Diff = एकूण Put OI − एकूण Call OI. Diff धन (positive) असेल तर Put जास्त लिहिले जातायत → बुल्स "
                "मजबूत. Diff ऋण (negative) असेल तर Call जास्त लिहिले जातायत → बेअर्स मजबूत. "
                "ΔDiff म्हणजे मागच्या 10 मिनिटांच्या तुलनेत Diff किती वाढला/घटला — म्हणजे ही दिशा 'अजून जोर धरतेय की कमी होतेय' हे सांगते.\n\n"
                "- 🟢 **BULLISH**: Diff धन + ΔDiff धन (वाढतोय) → बुलिश ट्रेंड मजबूत होतोय\n"
                "- 🔴 **BEARISH**: Diff ऋण + ΔDiff ऋण (आणखी घटतोय) → बेअरिश ट्रेंड मजबूत होतोय\n"
                "- 🔴 **BULLISH (Weakening)**: अजून Diff धन आहे, पण ΔDiff आता वाढत नाहीये → बुलिश जोर कमी होतोय, म्हणून रंग उलट "
                "(लाल) — पुढे बेअरिशकडे वळण्याचा इशारा\n"
                "- 🟢 **BEARISH (Weakening)**: अजून Diff ऋण आहे, पण ΔDiff आता घटत नाहीये → बेअरिश जोर कमी होतोय, म्हणून रंग उलट "
                "(हिरवा) — पुढे बुलिशकडे वळण्याचा इशारा"
            )

            # =========================================================
            # ८.५ Advanced OI Analysis (Professional) — OI-Price Matrix, PCR, Max Pain, Rollover
            # =========================================================
            st.markdown("---")
            st.subheader("📐 Advanced OI Analysis (Professional)")

            matrix_mode = "SWING" if trading_style == "SWING" else "INTRADAY"

            if matrix_mode == "SWING":
                prev_total_oi = get_previous_day_total_oi(symbol)
                # आजचा नवीनतम snapshot (किंमतीसह) — OI Diff Tracker सेक्शनने आत्ताच रेकॉर्ड केलेला
                prev_price = None
                conn_pm = sqlite3.connect(DB_PATH)
                cur_pm = conn_pm.cursor()
                cur_pm.execute(
                    "SELECT underlying_price FROM oi_diff_snapshots WHERE symbol=? AND trade_date < ? ORDER BY trade_date DESC, snapshot_time DESC LIMIT 1",
                    (symbol, today_str),
                )
                row_pm = cur_pm.fetchone()
                conn_pm.close()
                if row_pm:
                    prev_price = row_pm[0]
                current_total_oi_for_matrix = total_call_oi + total_put_oi
                oi_matrix_display = compute_oi_price_matrix(current_total_oi_for_matrix, prev_total_oi, underlying_price, prev_price)
                matrix_period_label = "आजचा वि. आधीचा ट्रेडिंग दिवस"
            else:
                # Intraday: गेल्या दोन 10-मिनिटांच्या snapshots मधून
                conn_pm = sqlite3.connect(DB_PATH)
                cur_pm = conn_pm.cursor()
                cur_pm.execute(
                    "SELECT total_call_oi, total_put_oi, underlying_price FROM oi_diff_snapshots WHERE symbol=? AND trade_date=? ORDER BY snapshot_time DESC LIMIT 2",
                    (symbol, today_str),
                )
                rows_pm = cur_pm.fetchall()
                conn_pm.close()
                if len(rows_pm) >= 2:
                    (call_now, put_now, price_now), (call_prev, put_prev, price_prev) = rows_pm[0], rows_pm[1]
                    oi_matrix_display = compute_oi_price_matrix(call_now + put_now, call_prev + put_prev, price_now, price_prev)
                else:
                    oi_matrix_display = None
                matrix_period_label = "गेल्या 10 मिनिटांत"

            pcr_val, pcr_bias = compute_pcr_signal(total_put_oi, total_call_oi)
            max_pain_strike_val = compute_max_pain(raw_chain)

            adv1, adv2 = st.columns(2)
            with adv1:
                st.markdown(f"##### 🔄 OI-Price Matrix ({trading_style})")
                if oi_matrix_display and oi_matrix_display["category"] != "INSUFFICIENT_DATA":
                    m_color = "#089981" if oi_matrix_display["bias"] == "BULLISH" else "#F23645"
                    st.markdown(
                        f"**{oi_matrix_display['category'].replace('_',' ').title()}** — "
                        f"<span style='color:{m_color};font-weight:bold;'>{oi_matrix_display['bias']}</span> "
                        f"({oi_matrix_display['strength']})",
                        unsafe_allow_html=True,
                    )
                    st.caption(f"एकूण (Call+Put) OI व किंमत बदल ({matrix_period_label}) वरून काढलेलं.")
                else:
                    st.info("पुरेसा डेटा अजून नाही" + (" (Swing साठी किमान एक आधीचा ट्रेडिंग दिवस लागतो)." if matrix_mode == "SWING" else "."))

            with adv2:
                st.markdown("##### ⚖️ PCR (Put-Call Ratio)")
                if pcr_val is not None:
                    pcr_color = "#089981" if pcr_bias == "BULLISH" else ("#F23645" if pcr_bias == "BEARISH" else "#787b86")
                    st.markdown(f"**PCR: {pcr_val}** — <span style='color:{pcr_color};font-weight:bold;'>{pcr_bias}</span>", unsafe_allow_html=True)
                    st.caption("टोकाच्या पातळीवर (>1.5 किंवा <0.5) Contrarian वाचला जातो — अति-एकतर्फी पोझिशनिंग अनेकदा उलटफेराचं लक्षण.")
                else:
                    st.info("PCR काढण्यासाठी पुरेसा OI डेटा नाही.")

            adv3, adv4 = st.columns(2)
            with adv3:
                st.markdown("##### 🎯 Max Pain")
                if max_pain_strike_val is not None:
                    diff_from_spot = max_pain_strike_val - underlying_price
                    st.metric("Max Pain Strike", f"{max_pain_strike_val:.0f}", f"स्पॉटपासून {diff_from_spot:+,.0f}")
                    st.caption("Expiry जवळ किंमत या strike कडे झुकण्याची शक्यता असते (सर्व उपलब्ध strikes वापरून काढलेलं).")
                else:
                    st.info("Max Pain काढण्यासाठी पुरेसा OI डेटा नाही.")

            with adv4:
                st.markdown("##### 📅 Rollover Analysis")
                st.caption("पुढच्या expiry चा डेटा लागतो म्हणून हे on-demand आहे (extra API कॉल्स).")
                if st.button("🔍 Rollover काढा", key="rollover_btn"):
                    with st.spinner("पुढच्या expiry चा डेटा फेच होत आहे..."):
                        near_chain_ro = raw_chain
                        next_chain_ro, next_expiry_ro = fetch_next_expiry_option_chain(token_input, symbol)
                        rollover_display = compute_rollover_proxy(near_chain_ro, next_chain_ro, atm_strike) if next_chain_ro else None
                        st.session_state["rollover_cache"] = rollover_display
                    if rollover_display:
                        st.metric("Rollover %", f"{rollover_display['rollover_pct']}%")
                        coc_str = f"₹{rollover_display['cost_of_carry']:+,.2f}" if rollover_display["cost_of_carry"] is not None else "N/A"
                        st.caption(
                            f"Cost-of-Carry (पुढची − जवळची synthetic future): {coc_str} → Bias: {rollover_display['bias']}\n\n"
                            f"Near OI: {rollover_display['near_expiry_total_oi']:,} · Next OI: {rollover_display['next_expiry_total_oi']:,}"
                        )
                    else:
                        st.warning("Rollover डेटा मिळाला नाही (पुढची expiry उपलब्ध नसेल किंवा API त्रुटी).")


            # =========================================================
            # ९. A1 SIGNAL ENGINE — Market Structure → Break/Pullback/Retest → RSI →
            #    Confirmation → VIX Filter → Strategy Selection → Risk/PoP → LIVE EXECUTION
            #    (सर्व टाईमफ्रेम्स Intraday/Swing style नुसार बदलतात — वर Direction Engine मध्ये सेट केलेले tf_cfg वापरून)
            # =========================================================
            st.markdown("---")
            st.subheader(f"🧬 A1 Signal Engine ({trading_style}) — पूर्ण पाईपलाईन")

            pipeline_direction = direction_final if "direction_final" in locals() and direction_final in ("BULLISH", "BEARISH") else None

            # Structure टाईमफ्रेम डेटा (आधीच Direction Engine साठी fetch केलेला df_structure_tf पुन्हा वापरणे)
            structure_info = classify_market_structure(df_structure_tf) if not df_structure_tf.empty else {"structure": "INSUFFICIENT_DATA", "last_swing_high": None, "last_swing_low": None}

            broke, broken_level = (False, None)
            pulled_back, retested = (False, False)
            confirmed_5m = False
            zone = None
            df_confirm_tf = pd.DataFrame()
            sr_levels = None
            trendline_support = None
            trendline_resistance = None
            trend_signal = {"gate_ok": True, "gate_reason": "पुरेसा डेटा नाही — गेट वगळला", "caution": None}

            # rsi_check नेहमी काढणे (दिशा NEUTRAL असली तरी) — Sideways Detection ला rsi_check["rsi"] लागतेच;
            # आधी हे फक्त pipeline_direction असेल तेव्हाच काढले जायचे, त्यामुळे Sideways मार्ग कधीच खरा ठरत नव्हता.
            rsi_check = rsi_momentum_and_divergence(df_structure_tf, rsi_series, pipeline_direction or "BULLISH")

            if pipeline_direction:
                broke, broken_level = detect_break(df_structure_tf, structure_info, pipeline_direction)
                pulled_back, retested = detect_pullback_retest(df_structure_tf, broken_level, pipeline_direction)
                zone = supply_demand_zone(structure_info, pipeline_direction)
                df_confirm_tf = df_rsi_tf if confirm_interval == rsi_interval else fetch_timeframe_df(
                    token_input, symbol, underlying_price, confirm_interval
                )
                confirmed_5m = confirm_5m(df_confirm_tf, pipeline_direction) if not df_confirm_tf.empty else False

                # --- Multi-level Support/Resistance + Trendline (Structure टाईमफ्रेमवर) ---
                sr_levels = find_support_resistance_levels(df_structure_tf)
                trendline_support = detect_trendline(df_structure_tf, swing_type="low")
                trendline_resistance = detect_trendline(df_structure_tf, swing_type="high")
                trend_signal = check_trend_signal(pipeline_direction, trendline_support, trendline_resistance, sr_levels)

            india_vix = fetch_india_vix(token_input)
            vix_ok = (india_vix is not None) and (india_vix <= vix_max_threshold)

            # --- OI Confirmation Gate — Intraday (10-min snapshot) किंवा Swing (OI-Price Matrix + PCR + Max Pain + Rollover) ---
            oi_signal_latest = None
            oi_confirmation_ok = True
            oi_gate_note = "N/A (गेट बंद आहे)"
            swing_gate_detail = None

            if trading_style == "INTRADAY" and enable_oi_gate and pipeline_direction:
                oi_signal_latest = get_latest_oi_signal(symbol)
                oi_confirmation_ok, oi_gate_note = check_oi_confirmation(pipeline_direction, oi_signal_latest, oi_gate_strictness)
            elif trading_style == "SWING" and enable_swing_oi_gate and pipeline_direction:
                _prev_total_oi_g = get_previous_day_total_oi(symbol)
                _conn_g = sqlite3.connect(DB_PATH)
                _cur_g = _conn_g.cursor()
                _cur_g.execute(
                    "SELECT underlying_price FROM oi_diff_snapshots WHERE symbol=? AND trade_date < ? ORDER BY trade_date DESC, snapshot_time DESC LIMIT 1",
                    (symbol, today_str),
                )
                _row_g = _cur_g.fetchone()
                _conn_g.close()
                _prev_price_g = _row_g[0] if _row_g else None

                _oi_matrix_g = compute_oi_price_matrix(total_call_oi + total_put_oi, _prev_total_oi_g, underlying_price, _prev_price_g)
                _pcr_val_g, _pcr_bias_g = compute_pcr_signal(total_put_oi, total_call_oi)
                _max_pain_g = compute_max_pain(raw_chain)
                _rollover_g = st.session_state.get("rollover_cache")  # वरील Advanced OI Analysis सेक्शनमधील बटणाने कॅश केलेला (ऐच्छिक)

                oi_confirmation_ok, swing_gate_detail = swing_oi_gate(
                    pipeline_direction, _oi_matrix_g, _pcr_bias_g, _max_pain_g, underlying_price, _rollover_g,
                    max_opposing=swing_max_opposing_signals,
                )
                oi_gate_note = (
                    f"Supporting: {len(swing_gate_detail['supporting'])}, Opposing: {len(swing_gate_detail['opposing'])} "
                    f"of {swing_gate_detail['total_signals']} signals"
                )

            # --- पाईपलाईन चेकलिस्ट दाखवणे ---
            pc1, pc2 = st.columns(2)
            with pc1:
                st.markdown(f"**Direction Engine:** {pipeline_direction or 'NEUTRAL / अपुरा डेटा'}")
                st.markdown(f"**Market Structure ({structure_tf_label}):** {structure_info['structure']}")
                st.markdown(f"**Break Detection:** {'✅ ब्रेक झाली' if broke else '❌ अजून नाही'}" + (f" (level: {broken_level:,.2f})" if broken_level else ""))
                st.markdown(f"**Pullback:** {'✅' if pulled_back else '❌'}   **Retest:** {'✅' if retested else '❌'}")
            with pc2:
                rsi_val_str = f"{rsi_check['rsi']:.1f}" if rsi_check["rsi"] is not None else "—"
                st.markdown(f"**RSI Momentum ({rsi_tf_label}):** {'✅ जुळते' if rsi_check['momentum_ok'] else '❌ जुळत नाही'} (RSI: {rsi_val_str})")
                st.markdown(f"**RSI Divergence:** {rsi_check['divergence']}")
                st.markdown(f"**Confirmation ({confirm_tf_label}):** {'✅' if confirmed_5m else '❌'}")
                st.markdown(f"**Supply/Demand Zone:** {zone if zone else '—'}")

            st.markdown(
                f"**Trendline Gate ({structure_tf_label}):** {'✅ ' + trend_signal['gate_reason'] if trend_signal['gate_ok'] else '❌ ' + trend_signal['gate_reason']}"
            )
            if trend_signal["caution"]:
                st.warning(f"⚠️ {trend_signal['caution']}")
            if sr_levels and (sr_levels.get("support") or sr_levels.get("resistance")):
                sr_parts = []
                if sr_levels["support"]:
                    sr_parts.append("Support: " + ", ".join(f"{s['level']:.0f} ({s['touches']}x)" for s in sr_levels["support"]))
                if sr_levels["resistance"]:
                    sr_parts.append("Resistance: " + ", ".join(f"{r['level']:.0f} ({r['touches']}x)" for r in sr_levels["resistance"]))
                st.caption(" · ".join(sr_parts))

            vix_str = f"{india_vix:.2f}" if india_vix is not None else "उपलब्ध नाही"
            st.markdown(f"**India VIX:** {vix_str} — {'✅ ट्रेडिंगसाठी ठीक' if vix_ok else '🚫 NO TRADE (VIX जास्त / अनुपलब्ध)'}")

            if trading_style == "INTRADAY" and enable_oi_gate:
                oi_display = oi_signal_latest if oi_signal_latest else "अनुपलब्ध"
                st.markdown(
                    f"**OI Confirmation Gate ({oi_gate_strictness}):** {'✅ जुळते' if oi_confirmation_ok else '❌ OI विरोधात'} "
                    f"— सद्य OI सिग्नल: {oi_display}"
                )
            elif trading_style == "SWING" and enable_swing_oi_gate:
                st.markdown(
                    f"**OI+PCR+MaxPain+Rollover Gate (Swing):** {'✅ जुळते' if oi_confirmation_ok else '❌ विरोधात'} — {oi_gate_note}"
                )
                if swing_gate_detail:
                    if swing_gate_detail["supporting"]:
                        st.caption("समर्थन देणारे: " + ", ".join(f"{name} ({bias})" for name, bias in swing_gate_detail["supporting"]))
                    if swing_gate_detail["opposing"]:
                        st.caption("विरोध करणारे: " + ", ".join(f"{name} ({bias})" for name, bias in swing_gate_detail["opposing"]))

            # --- सर्व गेट्स एकत्र तपासणे (डायरेक्शनल मार्ग) ---
            all_gates_passed = bool(
                pipeline_direction and broke and pulled_back and retested
                and rsi_check["momentum_ok"] and confirmed_5m and vix_ok and oi_confirmation_ok
                and trend_signal["gate_ok"]
            )

            # --- Sideways मार्ग — डायरेक्शन Engine NEUTRAL/MIXED असेल तेव्हाच तपासले जाते ---
            sideways_info = None
            if not pipeline_direction:
                sideways_info = classify_sideways(
                    df_structure_tf, structure_info, rsi_check, india_vix, vix_max_threshold,
                    tight_range_pct=sideways_tight_range_pct, max_range_pct=sideways_max_range_pct,
                )

            strategy_result = None
            lots, risk_amount = 0, 0.0
            available_margin = None

            if all_gates_passed:
                strategy_result = select_credit_spread(raw_chain, pipeline_direction, hedge_width_points, pop_threshold_pct)
            elif sideways_info and sideways_info["is_sideways"]:
                if sideways_info["strategy_type"] == "IRON_BUTTERFLY":
                    strategy_result = select_iron_butterfly(raw_chain, atm_strike, hedge_width_points, pop_threshold_pct)
                else:
                    strategy_result = select_iron_condor(raw_chain, atm_strike, step, hedge_width_points, pop_threshold_pct)

            if strategy_result:
                available_margin = get_available_margin(token_input)
                lots, risk_amount = compute_position_size(available_margin, risk_pct_per_trade, strategy_result["max_loss"], lot_size)

            st.markdown("---")
            st.subheader("📐 Strategy Selection & Risk Sizing")

            if sideways_info is not None:
                st.markdown(
                    f"**Sideways Check (Range: {sideways_info['range_pct']}%):** "
                    f"Structure {'✅' if sideways_info['structure_ok'] else '❌'} · "
                    f"RSI 40-60 {'✅' if sideways_info['rsi_ok'] else '❌'} · "
                    f"No Break {'✅' if sideways_info['no_break'] else '❌'} · "
                    f"Range ≤ threshold {'✅' if sideways_info['range_ok'] else '❌'} · "
                    f"VIX {'✅' if sideways_info['vix_ok'] else '❌'}"
                    + (f" → **{sideways_info['strategy_type']}**" if sideways_info["is_sideways"] else "")
                )

            sideways_qualified = bool(sideways_info and sideways_info["is_sideways"])

            if not all_gates_passed and not sideways_qualified:
                st.info("🚫 **FINAL A1 SIGNAL: NO TRADE** — ना directional गेट्स पूर्ण झाले, ना Sideways अटी जुळल्या.")
            elif strategy_result is None:
                st.warning(f"🚫 **NO TRADE** — दिलेल्या PoP ≥ {pop_threshold_pct}% अटीनुसार योग्य स्ट्रॅटेजी सापडली नाही.")
            else:
                legs = normalize_legs(strategy_result)
                pop_display = strategy_result.get("short_pop_pct", strategy_result.get("combined_pop_pct"))

                scol1, scol2, scol3 = st.columns(3)
                with scol1:
                    st.metric("Strategy", strategy_result["strategy"].replace("_", " "))
                    st.caption(f"PoP (approx): {pop_display}%")
                    for leg in legs:
                        st.caption(f"{leg['role'].replace('_',' ').title()}: **{leg['strike']:.0f}** ({leg['transaction_type']})")
                with scol2:
                    st.metric("Net Credit (per unit)", f"₹{strategy_result['net_credit']:.2f}")
                    st.metric("Max Profit / lot", f"₹{strategy_result['max_profit'] * lot_size:,.0f}")
                    st.metric("Max Loss / lot", f"₹{strategy_result['max_loss'] * lot_size:,.0f}")
                with scol3:
                    margin_str = f"₹{available_margin:,.0f}" if available_margin is not None else "अनुपलब्ध"
                    st.metric("Available Margin", margin_str)
                    st.metric(f"Risk Amount ({risk_pct_per_trade}%)", f"₹{risk_amount:,.0f}")
                    st.metric("Position Size", f"{lots} lot(s)")

                todays_pnl, todays_trade_count = get_todays_realized_pnl(symbol, trading_mode)
                circuit_breaker_ok = (todays_pnl > -max_daily_loss) and (todays_trade_count < max_trades_per_day)

                ist_now_time = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).time()
                entry_cutoff_ok = True
                if trading_style == "INTRADAY" and entry_cutoff_time is not None:
                    entry_cutoff_ok = ist_now_time < entry_cutoff_time

                st.caption(
                    f"आजचा वास्तविक P&L: ₹{todays_pnl:,.0f} · आजचे ट्रेड्स: {todays_trade_count}/{max_trades_per_day} · "
                    f"Circuit Breaker: {'🟢 OK' if circuit_breaker_ok else '🔴 BREACHED — नवीन ट्रेड ब्लॉक'} · "
                    f"Style: {trading_style}"
                )

                if lots < 1:
                    st.warning("🚫 **NO TRADE** — दिलेल्या Risk % नुसार 1 लॉटसाठीही पुरेसे मार्जिन उपलब्ध नाही.")
                elif not circuit_breaker_ok:
                    st.error("🚫 **NO TRADE** — दैनिक सर्किट ब्रेकर (कमाल तोटा / कमाल ट्रेड्स) गाठला गेला आहे.")
                elif not entry_cutoff_ok:
                    st.warning(f"🚫 **NO TRADE** — Intraday एंट्री कटऑफ वेळ ({entry_cutoff_time.strftime('%H:%M')} IST) उलटून गेली आहे.")
                else:
                    mode_label = "PAPER (Simulated)" if trading_mode == "PAPER" else "LIVE"
                    st.success(f"✅ **FINAL A1 SIGNAL: {mode_label}** — {strategy_result['strategy'].replace('_',' ')}, {lots} lot(s), सर्व गेट्स पास.")
                    if enable_live_trading and confirm_live_trading:
                        spinner_text = "Paper ऑर्डर सिम्युलेट होत आहे..." if trading_mode == "PAPER" else "लाईव्ह ऑर्डर प्लेस होत आहे..."
                        with st.spinner(spinner_text):
                            ok, resp = open_multi_leg_trade(
                                token_input, symbol, strategy_result, lots, lot_size,
                                sl_pct_of_max_loss, target_pct_of_max_profit, product_type,
                                trading_mode=trading_mode, trading_style=trading_style,
                            )
                        if ok:
                            result_emoji = "📝" if trading_mode == "PAPER" else "🟢"
                            st.success(f"{result_emoji} {mode_label} ऑर्डर प्लेस झाला — Trade ID: {resp['trade_id']}, Order IDs: {resp['order_ids']}")
                        else:
                            st.error(f"❌ ऑर्डर प्लेसमेंट अयशस्वी: {resp}")
                    else:
                        st.info("ℹ️ लाईव्ह एक्झिक्युशनसाठी साईडबारमध्ये 'ENABLE LIVE TRADING' + पुष्टीकरण दोन्ही टिक करा.")

            # --- उघड्या ट्रेड्सचे SL/Target/EOD मॉनिटरिंग (दर रनवर आपोआप तपासले जाते) ---
            if enable_live_trading and confirm_live_trading:
                eod_hour = eod_squareoff_time.hour if eod_squareoff_time else 15
                eod_minute = eod_squareoff_time.minute if eod_squareoff_time else 15
                closed_now = manage_open_trades(
                    token_input, symbol, product_type, eod_squareoff_hour=eod_hour, eod_squareoff_minute=eod_minute,
                    oi_reversal_exit_enabled=enable_oi_early_exit,
                )
                for c in closed_now:
                    emoji = "🟢" if c["reason"] == "TARGET" else "🔴"
                    mode_tag = "📝" if c.get("mode") == "PAPER" else "💰"
                    st.toast(f"{emoji}{mode_tag} Trade {c['trade_id']} बंद झाला ({c['reason']}) — P&L: ₹{c['pnl']:,.0f}")

            conn_lt = sqlite3.connect(DB_PATH)
            open_df = pd.read_sql_query(
                """SELECT trade_id AS "Trade ID", mode AS "Mode", strategy AS Strategy, short_strike AS "Short", long_strike AS "Long",
                          lots AS Lots, net_credit AS "Credit/unit", max_profit AS "Max Profit",
                          max_loss AS "Max Loss", entry_time AS "Entry Time"
                   FROM live_trades WHERE symbol=? AND status='OPEN' ORDER BY entry_time DESC""",
                conn_lt, params=(symbol,),
            )
            closed_df = pd.read_sql_query(
                """SELECT trade_id AS "Trade ID", mode AS "Mode", strategy AS Strategy, exit_reason AS "Exit Reason",
                          realized_pnl AS "Realized P&L", entry_time AS "Entry Time", exit_time AS "Exit Time"
                   FROM live_trades WHERE symbol=? AND trade_date=? ORDER BY exit_time DESC""",
                conn_lt, params=(symbol, datetime.date.today().strftime("%Y-%m-%d")),
            )
            conn_lt.close()

            if not open_df.empty:
                st.markdown("##### 📂 सद्य उघडे (OPEN) ट्रेड्स")
                st.dataframe(open_df, width='stretch')
            if not closed_df.empty:
                st.markdown("##### 📁 आजचे बंद झालेले ट्रेड्स")
                st.dataframe(closed_df, width='stretch')

            # =========================================================
            # 10. Full Market Analysis Report — download button
            # (kept as an audit trail for every decision, since the system trades live and unattended)
            # =========================================================
            st.markdown("---")
            st.subheader("📄 Full Market Analysis Report (PDF)")
            st.caption(
                "OI data, multi-timeframe (1 Day / 1H / style timeframe) market structure, charts, technical analysis, "
                "VIX/strategy/risk sizing, and the live trades log — all in one PDF. "
                "(Requires 'kaleido==0.2.1' in requirements.txt for charts to render.)"
            )

            if st.button("📊 Generate PDF Report"):
                with st.spinner("Building PDF report — fetching daily chart & news..."):
                    df_day_report = fetch_candles(token_input, symbol, underlying_price, interval="day")
                    structure_day = classify_market_structure(df_day_report, order=3)
                    structure_1h_report = classify_market_structure(df_1h, order=3)
                    structure_style_tf_report = structure_info  # already computed above in the A1 Engine, for the current style's timeframe
                    news_data = fetch_market_news()

                    # Safe fallback if Direction Engine's Supertrend/RSI aren't available yet
                    report_st_label = st_label if "st_label" in locals() else "N/A"
                    report_st_val = last_st_val if "last_st_val" in locals() else 0.0
                    report_rsi = last_rsi if "last_rsi" in locals() else 0.0

                    if strategy_result and lots >= 1 and 'circuit_breaker_ok' in locals() and circuit_breaker_ok:
                        mode_label = "PAPER (Simulated)" if trading_mode == "PAPER" else "LIVE"
                        final_signal_text = f"FINAL A1 SIGNAL: {mode_label} - {strategy_result['strategy'].replace('_',' ')}, {lots} lot(s)"
                    elif strategy_result and lots < 1:
                        final_signal_text = "NO TRADE - insufficient margin for even 1 lot (position size < 1 lot)"
                    elif (all_gates_passed or sideways_qualified) and strategy_result is None:
                        final_signal_text = f"NO TRADE - no strategy found meeting the PoP >= {pop_threshold_pct}% condition"
                    else:
                        final_signal_text = "NO TRADE - neither directional gates nor sideways conditions were met"

                    pdf_bytes = generate_market_analysis_report_pdf(
                        symbol, underlying_price, atm_strike,
                        df_day_report, df_1h, df_structure_tf, structure_tf_label,
                        structure_day, structure_1h_report, structure_style_tf_report,
                        pipeline_direction, sideways_info, report_st_label, report_st_val, report_rsi,
                        broke, broken_level, pulled_back, retested, rsi_check, confirmed_5m, zone,
                        india_vix, vix_ok, vix_max_threshold,
                        strategy_result, lots, lot_size, risk_amount, available_margin, risk_pct_per_trade, pop_threshold_pct,
                        final_signal_text,
                        df, hist_df, open_df, closed_df,
                        news_data,
                    )

                report_filename = f"A1_Market_Report_{symbol}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                st.download_button(
                    label="📥 Download Full Market Analysis Report (.pdf)",
                    data=pdf_bytes,
                    file_name=report_filename,
                    mime="application/pdf",
                )
                st.success("✅ रिपोर्ट तयार झाला — वरील बटणावर क्लिक करून डाऊनलोड करा.")

    else:
        st.error(f"❌ Upstox API Error: {status_msg}")

if auto_refresh:
    time.sleep(300)
    st.rerun()
