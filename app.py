import datetime
import os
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
    conn.commit()
    conn.close()

init_sqlite_db()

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


# --- ५. FETCH OPTION CHAIN ---
def fetch_upstox_option_chain(access_token, symbol):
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
                    target_expiry = expiries[0]
                    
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


def place_multi_leg_order(access_token, orders):
    """Upstox v2 Multi Order API — सर्व BUY (हेज) आधी, नंतर सर्व SELL एक्झिक्यूट होतात."""
    try:
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token.strip()}",
        }
        url = "https://api.upstox.com/v2/order/multi/place"
        res = requests.post(url, headers=headers, json=orders, timeout=15)
        try:
            body = res.json()
        except Exception:
            body = {"raw": res.text}
        return res.status_code, body
    except Exception as e:
        return None, {"error": str(e)}


def open_credit_spread_trade(access_token, symbol, spread, lots, lot_size, sl_pct_of_max_loss, target_pct_of_max_profit, product_type):
    """क्रेडिट स्प्रेड लाईव्ह उघडणे (हेज आधी विकत घेणे, नंतर शॉर्ट लेग विकणे) व DB मध्ये नोंद करणे."""
    qty = lots * lot_size
    orders = [
        {
            "quantity": qty, "product": product_type, "validity": "DAY", "price": 0,
            "tag": "A1_HEDGE", "instrument_token": spread["long_leg"]["instrument_key"],
            "order_type": "MARKET", "transaction_type": "BUY",
            "disclosed_quantity": 0, "trigger_price": 0, "is_amo": False,
        },
        {
            "quantity": qty, "product": product_type, "validity": "DAY", "price": 0,
            "tag": "A1_SHORT", "instrument_token": spread["short_leg"]["instrument_key"],
            "order_type": "MARKET", "transaction_type": "SELL",
            "disclosed_quantity": 0, "trigger_price": 0, "is_amo": False,
        },
    ]
    status_code, resp = place_multi_leg_order(access_token, orders)
    if status_code != 200 or resp.get("status") != "success":
        return False, resp

    order_ids = resp.get("data", {}).get("order_ids", [])
    max_loss_total = spread["max_loss"] * lot_size
    max_profit_total = spread["max_profit"] * lot_size
    sl_pnl_level = -(max_loss_total * (sl_pct_of_max_loss / 100.0))
    target_pnl_level = max_profit_total * (target_pct_of_max_profit / 100.0)

    trade_id = f"{symbol}_{int(time.time())}"
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO live_trades
           (trade_id, trade_date, symbol, strategy, short_strike, long_strike, short_instrument, long_instrument,
            lots, lot_size, net_credit, max_profit, max_loss, sl_pnl_level, target_pnl_level,
            entry_time, exit_time, exit_reason, realized_pnl, status, short_order_id, long_order_id)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            trade_id, datetime.date.today().strftime("%Y-%m-%d"), symbol, spread["strategy"],
            spread["short_leg"]["strike"], spread["long_leg"]["strike"],
            spread["short_leg"]["instrument_key"], spread["long_leg"]["instrument_key"],
            lots, lot_size, spread["net_credit"], max_profit_total, max_loss_total,
            sl_pnl_level, target_pnl_level,
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), None, None, None, "OPEN",
            order_ids[1] if len(order_ids) > 1 else None, order_ids[0] if order_ids else None,
        ),
    )
    conn.commit()
    conn.close()
    return True, {"trade_id": trade_id, "order_ids": order_ids}


def manage_open_trades(access_token, symbol, product_type):
    """उघड्या (OPEN) ट्रेड्सचे सद्य P&L तपासून SL / Target वर आपोआप बंद करणे."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """SELECT trade_id, short_instrument, long_instrument, lots, lot_size, net_credit,
                  sl_pnl_level, target_pnl_level FROM live_trades WHERE symbol=? AND status='OPEN'""",
        (symbol,),
    )
    open_trades = cur.fetchall()
    if not open_trades:
        conn.close()
        return []

    all_keys = list({t[1] for t in open_trades} | {t[2] for t in open_trades})
    ltp_map = fetch_ltp_map(access_token, all_keys)

    closed_summaries = []
    for (trade_id, short_key, long_key, lots, lot_size, net_credit, sl_level, target_level) in open_trades:
        short_ltp = ltp_map.get(short_key)
        long_ltp = ltp_map.get(long_key)
        if short_ltp is None or long_ltp is None:
            continue

        current_close_cost = short_ltp - long_ltp   # आता स्प्रेड बंद करायला किती किंमत मोजावी लागेल
        current_pnl = (net_credit - current_close_cost) * lots * lot_size

        exit_reason = None
        if current_pnl <= sl_level:
            exit_reason = "SL"
        elif current_pnl >= target_level:
            exit_reason = "TARGET"

        if exit_reason:
            qty = lots * lot_size
            close_orders = [
                {
                    "quantity": qty, "product": product_type, "validity": "DAY", "price": 0,
                    "tag": "A1_CLOSE_SHORT", "instrument_token": short_key,
                    "order_type": "MARKET", "transaction_type": "BUY",
                    "disclosed_quantity": 0, "trigger_price": 0, "is_amo": False,
                },
                {
                    "quantity": qty, "product": product_type, "validity": "DAY", "price": 0,
                    "tag": "A1_CLOSE_HEDGE", "instrument_token": long_key,
                    "order_type": "MARKET", "transaction_type": "SELL",
                    "disclosed_quantity": 0, "trigger_price": 0, "is_amo": False,
                },
            ]
            status_code, resp = place_multi_leg_order(access_token, close_orders)
            if status_code == 200 and resp.get("status") == "success":
                cur.execute(
                    """UPDATE live_trades SET status='CLOSED', exit_time=?, exit_reason=?, realized_pnl=?
                       WHERE trade_id=?""",
                    (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), exit_reason, round(current_pnl, 2), trade_id),
                )
                conn.commit()
                closed_summaries.append({"trade_id": trade_id, "reason": exit_reason, "pnl": round(current_pnl, 2)})

    conn.close()
    return closed_summaries


def get_todays_realized_pnl(symbol):
    """आजच्या दिवसात बंद झालेल्या (CLOSED) ट्रेड्सचा एकूण वास्तविक नफा/तोटा (डेली सर्किट ब्रेकरसाठी)."""
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT COALESCE(SUM(realized_pnl),0), COUNT(*) FROM live_trades WHERE symbol=? AND trade_date=? AND status='CLOSED'",
        (symbol, today_str),
    )
    total_pnl, closed_count = cur.fetchone()
    cur.execute(
        "SELECT COUNT(*) FROM live_trades WHERE symbol=? AND trade_date=?",
        (symbol, today_str),
    )
    total_trades_today = cur.fetchone()[0]
    conn.close()
    return total_pnl, total_trades_today


def build_report_chart_html(df, title, include_plotlyjs=False):
    """रिपोर्टसाठी एक साधा कँडलस्टिक चार्ट (Plotly) HTML-स्निपेट म्हणून तयार करणे."""
    if df is None or df.empty:
        return f"<p style='color:#9598a1;'>{title}: डेटा उपलब्ध नाही.</p>"
    fig = go.Figure(data=[go.Candlestick(
        x=df["timestamp"], open=df["open"], high=df["high"], low=df["low"], close=df["close"],
        increasing_line_color="#089981", decreasing_line_color="#F23645",
        increasing_fillcolor="#089981", decreasing_fillcolor="#F23645",
    )])
    fig.update_layout(
        title=title, template="plotly_dark", height=380,
        margin=dict(l=10, r=10, t=40, b=10),
        xaxis_rangeslider_visible=False,
        paper_bgcolor="#131722", plot_bgcolor="#131722",
        font=dict(family="Trebuchet MS, Arial, sans-serif", color="#d1d4dc", size=11),
    )
    return fig.to_html(full_html=False, include_plotlyjs=("cdn" if include_plotlyjs else False))


def df_to_html_table(df, empty_msg="डेटा उपलब्ध नाही."):
    if df is None or df.empty:
        return f"<p style='color:#9598a1;'>{empty_msg}</p>"
    return df.to_html(index=False, border=0, classes="rpt-table", justify="left")


def generate_market_analysis_report(
    symbol, underlying_price, atm_strike,
    df_day, df_1h, df_15m,
    structure_day, structure_1h, structure_15m,
    direction_final, last_st_dir_label, last_st_val, last_rsi,
    broke, broken_level, pulled_back, retested, rsi_check, confirmed_5m, zone,
    india_vix, vix_ok, vix_max_threshold,
    spread, lots, risk_amount, available_margin, risk_pct_per_trade, pop_threshold_pct,
    final_signal_text,
    chain_df, oi_hist_df, open_trades_df, closed_trades_df,
):
    """पूर्ण Market Analysis Report (OI डेटा + मल्टी-टाईमफ्रेम मार्केट स्ट्रक्चर + टेक्निकल्स + चार्ट्स) HTML स्वरूपात तयार करणे."""
    generated_at = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).strftime("%d-%b-%Y %H:%M:%S IST")

    chart_day_html = build_report_chart_html(df_day, "Daily (1D) Chart", include_plotlyjs=True)
    chart_1h_html = build_report_chart_html(df_1h, "1 Hour Chart")
    chart_15m_html = build_report_chart_html(df_15m, "15 Minute Chart")

    structure_rows = f"""
        <tr><td>1 Day</td><td>{structure_day['structure']}</td>
            <td>{structure_day.get('last_swing_high') or '—'}</td><td>{structure_day.get('last_swing_low') or '—'}</td></tr>
        <tr><td>1 Hour</td><td>{structure_1h['structure']}</td>
            <td>{structure_1h.get('last_swing_high') or '—'}</td><td>{structure_1h.get('last_swing_low') or '—'}</td></tr>
        <tr><td>15 Min</td><td>{structure_15m['structure']}</td>
            <td>{structure_15m.get('last_swing_high') or '—'}</td><td>{structure_15m.get('last_swing_low') or '—'}</td></tr>
    """

    if spread:
        strategy_html = f"""
        <table class="rpt-table">
            <tr><td>Strategy</td><td>{spread['strategy'].replace('_',' ')}</td></tr>
            <tr><td>Short Strike (PoP)</td><td>{spread['short_leg']['strike']:.0f} ({spread['short_pop_pct']}%)</td></tr>
            <tr><td>Long Strike (Hedge)</td><td>{spread['long_leg']['strike']:.0f}</td></tr>
            <tr><td>Net Credit / unit</td><td>₹{spread['net_credit']:.2f}</td></tr>
            <tr><td>Max Profit / lot</td><td>₹{spread['max_profit']:.2f}</td></tr>
            <tr><td>Max Loss / lot</td><td>₹{spread['max_loss']:.2f}</td></tr>
            <tr><td>PoP Threshold वापरलेला</td><td>{pop_threshold_pct}%</td></tr>
            <tr><td>Available Margin</td><td>{f"₹{available_margin:,.0f}" if available_margin is not None else "अनुपलब्ध"}</td></tr>
            <tr><td>Risk % / Amount</td><td>{risk_pct_per_trade}% (₹{risk_amount:,.0f})</td></tr>
            <tr><td>Position Size</td><td>{lots} lot(s)</td></tr>
        </table>
        """
    else:
        strategy_html = "<p style='color:#9598a1;'>या क्षणी कोणताही क्रेडिट स्प्रेड निवडला गेला नाही (गेट्स अपूर्ण किंवा PoP थ्रेशोल्ड न जुळणे).</p>"

    html = f"""
    <!DOCTYPE html>
    <html lang="mr">
    <head>
    <meta charset="utf-8">
    <title>A1 Trading System — Market Analysis Report — {symbol}</title>
    <style>
        body {{ background-color:#131722; color:#d1d4dc; font-family:'Trebuchet MS', Arial, sans-serif; padding:24px; }}
        h1 {{ color:#2962FF; border-bottom:2px solid #2a2e3d; padding-bottom:10px; }}
        h2 {{ color:#d1d4dc; margin-top:36px; border-left:4px solid #2962FF; padding-left:10px; }}
        h3 {{ color:#9598a1; }}
        .meta {{ color:#9598a1; font-size:13px; margin-bottom:20px; }}
        .rpt-table {{ border-collapse: collapse; width:100%; margin:10px 0 20px 0; font-size:13px; }}
        .rpt-table td, .rpt-table th {{ border:1px solid #2a2e3d; padding:6px 10px; text-align:left; }}
        .rpt-table th {{ background-color:#1e222d; color:#787b86; }}
        .badge {{ display:inline-block; padding:4px 12px; border-radius:4px; font-weight:bold; }}
        .green {{ color:#089981; }} .red {{ color:#F23645; }} .grey {{ color:#9598a1; }}
        footer {{ margin-top:40px; color:#787b86; font-size:12px; border-top:1px solid #2a2e3d; padding-top:12px; }}
    </style>
    </head>
    <body>
        <h1>📊 A1 Trading System — Market Analysis Report</h1>
        <div class="meta">
            Symbol: <b>{symbol}</b> &nbsp;|&nbsp; Spot: <b>₹{underlying_price:,.2f}</b> &nbsp;|&nbsp; ATM Strike: <b>{atm_strike:.0f}</b>
            &nbsp;|&nbsp; Generated: <b>{generated_at}</b>
        </div>

        <h2>1. मल्टी-टाईमफ्रेम मार्केट स्ट्रक्चर (Day / 1H / 15M)</h2>
        <table class="rpt-table">
            <tr><th>Timeframe</th><th>Structure</th><th>Last Swing High</th><th>Last Swing Low</th></tr>
            {structure_rows}
        </table>

        <h2>2. चार्ट्स</h2>
        <h3>Daily</h3>{chart_day_html}
        <h3>1 Hour</h3>{chart_1h_html}
        <h3>15 Minute</h3>{chart_15m_html}

        <h2>3. Direction Engine व टेक्निकल अ‍ॅनालिसिस</h2>
        <table class="rpt-table">
            <tr><td>Direction Engine Output</td><td>{direction_final or 'NEUTRAL / अपुरा डेटा'}</td></tr>
            <tr><td>Supertrend (1H)</td><td>{last_st_dir_label} (Level: {last_st_val:,.2f})</td></tr>
            <tr><td>RSI-14 (15M)</td><td>{last_rsi:.1f}</td></tr>
            <tr><td>Break Detection</td><td>{'✅ ब्रेक झाली' if broke else '❌ नाही'} {f"(level: {broken_level:,.2f})" if broken_level else ""}</td></tr>
            <tr><td>Pullback / Retest</td><td>{'✅' if pulled_back else '❌'} / {'✅' if retested else '❌'}</td></tr>
            <tr><td>RSI Momentum</td><td>{'✅ जुळते' if rsi_check['momentum_ok'] else '❌ जुळत नाही'} (RSI: {f"{rsi_check['rsi']:.1f}" if rsi_check['rsi'] is not None else '—'})</td></tr>
            <tr><td>RSI Divergence</td><td>{rsi_check['divergence']}</td></tr>
            <tr><td>5M Confirmation</td><td>{'✅' if confirmed_5m else '❌'}</td></tr>
            <tr><td>Supply/Demand Zone</td><td>{zone if zone else '—'}</td></tr>
        </table>

        <h2>4. Option Chain OI डेटा (ATM ±6 strikes)</h2>
        {df_to_html_table(chain_df)}

        <h2>5. Put-Call OI Diff Tracker (आजचा इतिहास, दर 10 मिनिटे)</h2>
        {df_to_html_table(oi_hist_df)}

        <h2>6. India VIX Filter व Strategy Selection</h2>
        <p>India VIX: <b>{f"{india_vix:.2f}" if india_vix is not None else "अनुपलब्ध"}</b>
           (कमाल मर्यादा: {vix_max_threshold}) — {'✅ ट्रेडिंगसाठी ठीक' if vix_ok else '🚫 NO TRADE'}</p>
        {strategy_html}

        <h2>7. Final A1 Signal</h2>
        <p style="font-size:18px;font-weight:bold;">{final_signal_text}</p>

        <h2>8. Live Trades Log</h2>
        <h3>सद्य उघडे (OPEN) ट्रेड्स</h3>
        {df_to_html_table(open_trades_df, "सद्य कोणतेही उघडे ट्रेड्स नाहीत.")}
        <h3>आजचे बंद झालेले ट्रेड्स</h3>
        {df_to_html_table(closed_trades_df, "आज अजून कोणतेही ट्रेड्स बंद झालेले नाहीत.")}

        <footer>
            हा रिपोर्ट AMW A1 Trading System (app.py) द्वारे स्वयंचलितपणे तयार केला आहे — वैयक्तिक रेकॉर्ड-कीपिंग व
            ट्रेडिंग निर्णयांचे ऑडिट ट्रेल यासाठी. ही गुंतवणूक सल्ला नाही.
        </footer>
    </body>
    </html>
    """
    return html


st.sidebar.title("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])

# --- नवीन टाइमफ्रेम निवडण्याची सुविधा ---
timeframe_option = st.sidebar.selectbox("चार्ट टाईमफ्रेम (Timeframe):", ["1minute", "30minute", "day"], index=1)

# --- चार्ट टाईप निवडण्याची सुविधा (Candlestick / Line) ---
chart_type = st.sidebar.radio("चार्ट टाईप:", ["Candlestick", "Line"], index=0, horizontal=True)


secrets_token = ""
if "upstox" in st.secrets and "access_token" in st.secrets["upstox"]:
    secrets_token = st.secrets["upstox"]["access_token"]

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
max_trades_per_day = st.sidebar.number_input("दिवसाला जास्तीत जास्त ट्रेड्स", min_value=1, value=3, step=1)
max_daily_loss = st.sidebar.number_input("दैनिक कमाल तोटा ₹ (Circuit Breaker)", min_value=500, value=5000, step=500)
product_type = st.sidebar.selectbox("Order Product Type", ["I", "D"], index=0, help="I = Intraday (ब्रोकर आपोआप स्क्वेअर-ऑफ करतो, सुरक्षित डीफॉल्ट), D = Delivery/Carryforward")

st.sidebar.markdown("### 🔴 लाईव्ह ट्रेडिंग")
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

        config = {
            "scrollZoom": True,
            "displaylogo": False,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
        }
        st.plotly_chart(fig, use_container_width=True, config=config)

        # =========================================================
        # ७.५ DIRECTION ENGINE — 1H Supertrend + 15M RSI-14 → BULLISH / BEARISH
        # (मुख्य चार्टच्या टाईमफ्रेम निवडीपासून स्वतंत्र — पाईपलाईन डायग्रामप्रमाणे नेहमी 1H/15M वापरते)
        # =========================================================
        st.markdown("---")
        st.subheader("🧭 Direction Engine — 1H Supertrend + 15M RSI-14")

        df_30m_for_1h = fetch_candles(token_input, symbol, underlying_price, interval="30minute")
        df_1h = resample_to_1h(df_30m_for_1h)
        st_line, st_dir = calculate_supertrend(df_1h, period=10, multiplier=3)

        df_15m = fetch_candles(token_input, symbol, underlying_price, interval="15minute")
        rsi_15m = calculate_rsi(df_15m, period=14) if not df_15m.empty else pd.Series(dtype=float)

        supertrend_ok = len(st_dir) > 0
        rsi_ok = len(rsi_15m) > 0

        if supertrend_ok and rsi_ok:
            last_st_dir = int(st_dir.iloc[-1])          # 1 = up, -1 = down
            last_st_val = float(st_line.iloc[-1])
            last_rsi = float(rsi_15m.iloc[-1])

            st_label = "🟢 UP" if last_st_dir == 1 else "🔴 DOWN"

            # Direction Engine combine logic: Supertrend(1H) दिशा + RSI(15M) पातळी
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
                st.metric("Supertrend (1H)", st_label, f"Level: {last_st_val:,.2f}")
            with dcol2:
                rsi_zone = "Overbought" if last_rsi >= 70 else ("Oversold" if last_rsi <= 30 else "Neutral zone")
                st.metric("RSI-14 (15M)", f"{last_rsi:.1f}", rsi_zone)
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
            st.info("Direction Engine साठी पुरेसा 1H / 15M डेटा अजून उपलब्ध नाही (मार्केट सुरू झाल्यावर किंवा काही मिनिटांनी पुन्हा तपासा).")

        st.caption(
            "पुढील पाईपलाईन स्टेजेस (Market Structure, Break/Pullback/Retest, RSI Divergence, 5M Confirmation, "
            "Supply/Demand Zone, India VIX Filter, Strategy Selection, PoP/Hedge/Risk, Position Sizing, Final A1 Signal) "
            "खाली 'A1 Signal Engine — पूर्ण पाईपलाईन' या सेक्शनमध्ये दाखवले आहेत."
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
        
        st.dataframe(styled_df, use_container_width=True, height=500)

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
               (symbol, trade_date, snapshot_time, total_call_oi, total_put_oi, diff, delta_diff, signal)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (symbol, today_str, snapshot_time, total_call_oi, total_put_oi, current_diff, delta_diff, oi_signal)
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

        st.dataframe(styled_hist, use_container_width=True, height=450)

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
        # ९. A1 SIGNAL ENGINE — Market Structure → Break/Pullback/Retest → RSI →
        #    5M Confirmation → VIX Filter → Strategy Selection → Risk/PoP → LIVE EXECUTION
        # =========================================================
        st.markdown("---")
        st.subheader("🧬 A1 Signal Engine — पूर्ण पाईपलाईन")

        pipeline_direction = direction_final if "direction_final" in locals() and direction_final in ("BULLISH", "BEARISH") else None

        # 15M डेटा (आधीच Direction Engine साठी fetch केलेला df_15m पुन्हा वापरणे)
        structure_info = classify_market_structure(df_15m) if not df_15m.empty else {"structure": "INSUFFICIENT_DATA", "last_swing_high": None, "last_swing_low": None}

        broke, broken_level = (False, None)
        pulled_back, retested = (False, False)
        rsi_check = {"momentum_ok": False, "divergence": "NONE", "rsi": None}
        confirmed_5m = False
        zone = None
        df_5m = pd.DataFrame()

        if pipeline_direction:
            broke, broken_level = detect_break(df_15m, structure_info, pipeline_direction)
            pulled_back, retested = detect_pullback_retest(df_15m, broken_level, pipeline_direction)
            rsi_check = rsi_momentum_and_divergence(df_15m, rsi_15m, pipeline_direction)
            zone = supply_demand_zone(structure_info, pipeline_direction)
            df_5m = fetch_candles(token_input, symbol, underlying_price, interval="5minute")
            confirmed_5m = confirm_5m(df_5m, pipeline_direction) if not df_5m.empty else False

        india_vix = fetch_india_vix(token_input)
        vix_ok = (india_vix is not None) and (india_vix <= vix_max_threshold)

        # --- पाईपलाईन चेकलिस्ट दाखवणे ---
        pc1, pc2 = st.columns(2)
        with pc1:
            st.markdown(f"**Direction Engine:** {pipeline_direction or 'NEUTRAL / अपुरा डेटा'}")
            st.markdown(f"**Market Structure (15M):** {structure_info['structure']}")
            st.markdown(f"**Break Detection:** {'✅ ब्रेक झाली' if broke else '❌ अजून नाही'}" + (f" (level: {broken_level:,.2f})" if broken_level else ""))
            st.markdown(f"**Pullback:** {'✅' if pulled_back else '❌'}   **Retest:** {'✅' if retested else '❌'}")
        with pc2:
            rsi_val_str = f"{rsi_check['rsi']:.1f}" if rsi_check["rsi"] is not None else "—"
            st.markdown(f"**RSI Momentum (15M):** {'✅ जुळते' if rsi_check['momentum_ok'] else '❌ जुळत नाही'} (RSI: {rsi_val_str})")
            st.markdown(f"**RSI Divergence:** {rsi_check['divergence']}")
            st.markdown(f"**5M Confirmation:** {'✅' if confirmed_5m else '❌'}")
            st.markdown(f"**Supply/Demand Zone:** {zone if zone else '—'}")

        vix_str = f"{india_vix:.2f}" if india_vix is not None else "उपलब्ध नाही"
        st.markdown(f"**India VIX:** {vix_str} — {'✅ ट्रेडिंगसाठी ठीक' if vix_ok else '🚫 NO TRADE (VIX जास्त / अनुपलब्ध)'}")

        # --- सर्व गेट्स एकत्र तपासणे ---
        all_gates_passed = bool(
            pipeline_direction and broke and pulled_back and retested
            and rsi_check["momentum_ok"] and confirmed_5m and vix_ok
        )

        spread = None
        lots, risk_amount = 0, 0.0
        hedge_ok = False
        available_margin = None

        if all_gates_passed:
            spread = select_credit_spread(raw_chain, pipeline_direction, hedge_width_points, pop_threshold_pct)
            if spread:
                hedge_ok = True  # hedge width थेट user-configured hedge_width_points नुसारच निवडला जातो
                available_margin = get_available_margin(token_input)
                lots, risk_amount = compute_position_size(available_margin, risk_pct_per_trade, spread["max_loss"], lot_size)

        st.markdown("---")
        st.subheader("📐 Strategy Selection & Risk Sizing")

        if not all_gates_passed:
            st.info("🚫 **FINAL A1 SIGNAL: NO TRADE** — वरील पाईपलाईनमधील सर्व स्टेजेस अजून पूर्ण / पुष्टी झालेले नाहीत.")
        elif spread is None:
            st.warning(f"🚫 **NO TRADE** — दिलेल्या PoP ≥ {pop_threshold_pct}% अटीनुसार योग्य क्रेडिट स्प्रेड सापडला नाही.")
        else:
            scol1, scol2, scol3 = st.columns(3)
            with scol1:
                st.metric("Strategy", spread["strategy"].replace("_", " "))
                st.metric("Short Strike (PoP)", f"{spread['short_leg']['strike']:.0f} ({spread['short_pop_pct']}%)")
                st.metric("Long Strike (Hedge)", f"{spread['long_leg']['strike']:.0f}")
            with scol2:
                st.metric("Net Credit (per unit)", f"₹{spread['net_credit']:.2f}")
                st.metric("Max Profit / lot", f"₹{spread['max_profit'] * lot_size:,.0f}")
                st.metric("Max Loss / lot", f"₹{spread['max_loss'] * lot_size:,.0f}")
            with scol3:
                margin_str = f"₹{available_margin:,.0f}" if available_margin is not None else "अनुपलब्ध"
                st.metric("Available Margin", margin_str)
                st.metric(f"Risk Amount ({risk_pct_per_trade}%)", f"₹{risk_amount:,.0f}")
                st.metric("Position Size", f"{lots} lot(s)")

            todays_pnl, todays_trade_count = get_todays_realized_pnl(symbol)
            circuit_breaker_ok = (todays_pnl > -max_daily_loss) and (todays_trade_count < max_trades_per_day)

            st.caption(
                f"आजचा वास्तविक P&L: ₹{todays_pnl:,.0f} · आजचे ट्रेड्स: {todays_trade_count}/{max_trades_per_day} · "
                f"Circuit Breaker: {'🟢 OK' if circuit_breaker_ok else '🔴 BREACHED — नवीन ट्रेड ब्लॉक'}"
            )

            if lots < 1:
                st.warning("🚫 **NO TRADE** — दिलेल्या Risk % नुसार 1 लॉटसाठीही पुरेसे मार्जिन उपलब्ध नाही.")
            elif not circuit_breaker_ok:
                st.error("🚫 **NO TRADE** — दैनिक सर्किट ब्रेकर (कमाल तोटा / कमाल ट्रेड्स) गाठला गेला आहे.")
            else:
                st.success(f"✅ **FINAL A1 SIGNAL: LIVE** — {spread['strategy'].replace('_',' ')}, {lots} lot(s), सर्व गेट्स पास.")
                if enable_live_trading and confirm_live_trading:
                    with st.spinner("लाईव्ह ऑर्डर प्लेस होत आहे..."):
                        ok, resp = open_credit_spread_trade(
                            token_input, symbol, spread, lots, lot_size,
                            sl_pct_of_max_loss, target_pct_of_max_profit, product_type,
                        )
                    if ok:
                        st.success(f"🟢 लाईव्ह ऑर्डर प्लेस झाला — Trade ID: {resp['trade_id']}, Order IDs: {resp['order_ids']}")
                    else:
                        st.error(f"❌ ऑर्डर प्लेसमेंट अयशस्वी: {resp}")
                else:
                    st.info("ℹ️ लाईव्ह एक्झिक्युशनसाठी साईडबारमध्ये 'ENABLE LIVE TRADING' + पुष्टीकरण दोन्ही टिक करा.")

        # --- उघड्या ट्रेड्सचे SL/Target मॉनिटरिंग (दर रनवर आपोआप तपासले जाते) ---
        if enable_live_trading and confirm_live_trading:
            closed_now = manage_open_trades(token_input, symbol, product_type)
            for c in closed_now:
                emoji = "🟢" if c["reason"] == "TARGET" else "🔴"
                st.toast(f"{emoji} Trade {c['trade_id']} बंद झाला ({c['reason']}) — P&L: ₹{c['pnl']:,.0f}")

        conn_lt = sqlite3.connect(DB_PATH)
        open_df = pd.read_sql_query(
            """SELECT trade_id AS "Trade ID", strategy AS Strategy, short_strike AS "Short", long_strike AS "Long",
                      lots AS Lots, net_credit AS "Credit/unit", max_profit AS "Max Profit",
                      max_loss AS "Max Loss", entry_time AS "Entry Time"
               FROM live_trades WHERE symbol=? AND status='OPEN' ORDER BY entry_time DESC""",
            conn_lt, params=(symbol,),
        )
        closed_df = pd.read_sql_query(
            """SELECT trade_id AS "Trade ID", strategy AS Strategy, exit_reason AS "Exit Reason",
                      realized_pnl AS "Realized P&L", entry_time AS "Entry Time", exit_time AS "Exit Time"
               FROM live_trades WHERE symbol=? AND trade_date=? ORDER BY exit_time DESC""",
            conn_lt, params=(symbol, datetime.date.today().strftime("%Y-%m-%d")),
        )
        conn_lt.close()

        if not open_df.empty:
            st.markdown("##### 📂 सद्य उघडे (OPEN) ट्रेड्स")
            st.dataframe(open_df, use_container_width=True)
        if not closed_df.empty:
            st.markdown("##### 📁 आजचे बंद झालेले ट्रेड्स")
            st.dataframe(closed_df, use_container_width=True)

        # =========================================================
        # १०. संपूर्ण Market Analysis Report — डाऊनलोड बटण
        # (सिस्टीम लाईव्ह ऑटो-ट्रेडिंग करत असल्याने प्रत्येक निर्णयाचा ऑडिट ट्रेल ठेवण्यासाठी)
        # =========================================================
        st.markdown("---")
        st.subheader("📄 संपूर्ण Market Analysis Report")
        st.caption(
            "OI डेटा, मल्टी-टाईमफ्रेम (1 Day / 1H / 15M) मार्केट स्ट्रक्चर, चार्ट्स, टेक्निकल अ‍ॅनालिसिस, "
            "VIX/स्ट्रॅटेजी/रिस्क सिझिंग व लाईव्ह ट्रेड्स लॉग — हे सर्व एका HTML फाईलमध्ये."
        )

        if st.button("📊 रिपोर्ट तयार करा (Generate Report)"):
            with st.spinner("रिपोर्ट तयार होत आहे — Daily चार्ट फेच केला जातोय..."):
                df_day_report = fetch_candles(token_input, symbol, underlying_price, interval="day")
                structure_day = classify_market_structure(df_day_report, order=3)
                structure_1h_report = classify_market_structure(df_1h, order=3)
                structure_15m_report = structure_info  # आधीच A1 Engine मध्ये गणित केलेले

                # Direction Engine मधील Supertrend/RSI उपलब्ध नसल्यास सुरक्षित fallback
                report_st_label = st_label if "st_label" in locals() else "अनुपलब्ध"
                report_st_val = last_st_val if "last_st_val" in locals() else 0.0
                report_rsi = last_rsi if "last_rsi" in locals() else 0.0

                if all_gates_passed and spread and lots >= 1 and 'circuit_breaker_ok' in locals() and circuit_breaker_ok:
                    final_signal_text = f"✅ FINAL A1 SIGNAL: LIVE — {spread['strategy'].replace('_',' ')}, {lots} lot(s)"
                elif all_gates_passed and spread and lots < 1:
                    final_signal_text = "🚫 NO TRADE — पुरेसे मार्जिन उपलब्ध नाही (position size < 1 lot)"
                elif all_gates_passed and spread is None:
                    final_signal_text = f"🚫 NO TRADE — PoP ≥ {pop_threshold_pct}% अटीनुसार योग्य स्प्रेड सापडला नाही"
                else:
                    final_signal_text = "🚫 NO TRADE — पाईपलाईनमधील सर्व गेट्स अजून पूर्ण झालेले नाहीत"

                report_html = generate_market_analysis_report(
                    symbol, underlying_price, atm_strike,
                    df_day_report, df_1h, df_15m,
                    structure_day, structure_1h_report, structure_15m_report,
                    pipeline_direction, report_st_label, report_st_val, report_rsi,
                    broke, broken_level, pulled_back, retested, rsi_check, confirmed_5m, zone,
                    india_vix, vix_ok, vix_max_threshold,
                    spread, lots, risk_amount, available_margin, risk_pct_per_trade, pop_threshold_pct,
                    final_signal_text,
                    df, hist_df, open_df, closed_df,
                )

            report_filename = f"A1_Market_Report_{symbol}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            st.download_button(
                label="📥 Download Full Market Analysis Report (.html)",
                data=report_html,
                file_name=report_filename,
                mime="text/html",
            )
            st.success("✅ रिपोर्ट तयार झाला — वरील बटणावर क्लिक करून डाऊनलोड करा.")

    else:
        st.error(f"❌ Upstox API Error: {status_msg}")

if auto_refresh:
    time.sleep(300)
    st.rerun()
