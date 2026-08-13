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

# --- १. पेज कॉन्फिगरेशन आणि CSS ---
st.set_page_config(
    page_title="Upstox Option Terminal Pro (Live Chart)",
    page_icon="📈",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #131722; color: #d1d4dc; }
    .stMetric { background-color: #1e222d; padding: 12px; border-radius: 6px; border: 1px solid #2a2e3d; }
    </style>
    """,
    unsafe_allow_html=True,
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
def calculate_vwap(df):
    tp = (df["high"] + df["low"] + df["close"]) / 3
    vol = df["volume"].replace(0, 1)
    return (tp * vol).cumsum() / vol.cumsum()

def calculate_rsi(df, period=14):
    delta = df["close"].diff()
    gain = delta.where(delta > 0, 0).rolling(window=period, min_periods=1).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period, min_periods=1).mean()
    rs = gain / loss.replace(0, 1e-10)
    return 100 - (100 / (1 + rs))

def generate_fallback_candles(spot_price):
    now = datetime.datetime.now()
    times = [now - datetime.timedelta(minutes=15 * i) for i in range(25)][::-1]
    base = spot_price if spot_price > 0 else 24500
    data = []
    curr = base
    for t in times:
        op = curr + np.random.uniform(-15, 15)
        hi = op + np.random.uniform(5, 25)
        lo = op - np.random.uniform(5, 25)
        cl = np.random.uniform(lo, hi)
        curr = cl
        data.append({"timestamp": t, "open": op, "high": hi, "low": lo, "close": cl, "volume": np.random.randint(1000, 5000)})
    return pd.DataFrame(data)

# --- ४. FETCH CANDLES ENGINE ---
def fetch_candles(access_token, symbol, current_spot):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    url = f"https://api.upstox.com/v2/historical-candle/{requests.utils.quote(instrument_key)}/15minute/{today_str}"
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
    
    api_df = pd.DataFrame()
    try:
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            data = res.json().get("data", {}).get("candles", [])
            if data:
                api_df = pd.DataFrame(data, columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
                api_df["timestamp"] = pd.to_datetime(api_df["timestamp"])
                api_df = api_df.sort_values("timestamp").reset_index(drop=True)
                save_candles_to_db(symbol, "15min", api_df)
    except Exception:
        pass
        
    db_df = load_candles_from_db(symbol, "15min")
    if not api_df.empty and not db_df.empty:
        df_15m = pd.concat([db_df, api_df]).drop_duplicates(subset=["timestamp"]).sort_values("timestamp").reset_index(drop=True)
    elif not api_df.empty:
        df_15m = api_df
    elif not db_df.empty:
        df_15m = db_df
    else:
        df_15m = generate_fallback_candles(current_spot)
        
    df_15m = df_15m.sort_values("timestamp").reset_index(drop=True)
    df_15m["vwap"] = calculate_vwap(df_15m)
    df_15m["rsi"] = calculate_rsi(df_15m)
    return df_15m

# --- ५. FETCH OPTION CHAIN ---
def fetch_upstox_option_chain(access_token, symbol):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {access_token.strip()}"
    }
    
    try:
        # १. सर्वात आधी उपलब्ध एक्सपायरी डेट फेच करणे
        expiry_url = f"https://api.upstox.com/v2/option/contract?instrument_key={requests.utils.quote(instrument_key)}"
        exp_res = requests.get(expiry_url, headers=headers, timeout=8)
        
        target_expiry = None
        if exp_res.status_code == 200:
            exp_data = exp_res.json().get("data", [])
            if exp_data:
                # सर्व एक्सपायरी तारखा सॉर्ट करून पहिली (जवळची) तारीख निवडणे
                expiries = sorted(list(set([item.get("expiry") for item in exp_data if item.get("expiry")])))
                if expiries:
                    target_expiry = expiries[0]
                    
        # जर एक्सपायरी भेटली नाही तर आजची तारीख किंवा डिफाल्ट वापरणे
        if not target_expiry:
            target_expiry = datetime.date.today().strftime("%Y-%m-%d")
            
        # २. आता अचूक एक्सपायरी डेटसह ऑप्शन चेन कॉल करणे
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




def generate_fallback_option_chain(symbol):
    spot = 24500 if symbol == "NIFTY" else 51000
    step = 50 if symbol == "NIFTY" else 100
    fallback_data = []
    for i in range(-5, 6):
        strike = spot + (i * step)
        fallback_data.append({
            "strike_price": strike,
            "underlying_spot_price": spot,
            "call_options": {"market_data": {"oi": 150000, "ltp": 120.5}},
            "put_options": {"market_data": {"oi": 160000, "ltp": 115.0}}
        })
    return fallback_data

# --- ६. साईडबार सेटिंग्ज ---
st.sidebar.title("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])

secrets_token = ""
if "upstox" in st.secrets and "access_token" in st.secrets["upstox"]:
    secrets_token = st.secrets["upstox"]["access_token"]

token_input = st.sidebar.text_input("Upstox Access Token:", value=secrets_token, type="password")
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (३० सेकंद)", value=True)

# --- ७. मुख्य डॅशबोर्ड लॉजिक ---
if token_input.strip():
    raw_chain, status_msg = fetch_upstox_option_chain(token_input, symbol)
    
    if status_msg == "SUCCESS" and raw_chain:
        underlying_price = raw_chain[0].get("underlying_spot_price", 0) if raw_chain else 0
        step = 50 if symbol == "NIFTY" else 100
        atm_strike = round(underlying_price / step) * step if underlying_price > 0 else 0
        
        st.title(f"📈 Upstox Option Terminal ({symbol})")
        st.metric(label=f"{symbol} Spot Price", value=f"₹{underlying_price:,.2f}")
        
        df_15m = fetch_candles(token_input, symbol, underlying_price)
        
        st.markdown("---")
        st.subheader(f"📊 {symbol} Live Candlestick & RSI Chart")
        
        fig = make_subplots(
            rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04,
            subplot_titles=(f"{symbol} Price Action & VWAP", "RSI (14) Indicator"),
            row_heights=[0.7, 0.3]
        )
        
        fig.add_trace(go.Candlestick(
            x=df_15m["timestamp"], open=df_15m["open"], high=df_15m["high"],
            low=df_15m["low"], close=df_15m["close"], name="Price",
            increasing_line_color="#00E676", decreasing_line_color="#FF1744"
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=df_15m["timestamp"], y=df_15m["vwap"], mode="lines",
            name="VWAP", line=dict(color="#FFD700", width=2)
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=df_15m["timestamp"], y=df_15m["rsi"], mode="lines",
            name="RSI", line=dict(color="#2962FF", width=2)
        ), row=2, col=1)
        
        fig.add_hline(y=70, line_dash="dash", line_color="#FF1744", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="#00E676", row=2, col=1)
        
        fig.update_layout(
            template="plotly_dark", height=480, xaxis_rangeslider_visible=False,
            paper_bgcolor="#131722", plot_bgcolor="#1e222d", margin=dict(l=10, r=10, t=30, b=10)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # --- डेटाबेस बेसलाइनवरून अचूक OI Change स्वतः कॅल्क्युलेट करणे ---
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        chain_data = []
        for item in raw_chain:
            strike = item.get("strike_price", 0)
            if (atm_strike - 10 * step) <= strike <= (atm_strike + 10 * step):
                call_opt = item.get("call_options", {}) or {}
                put_opt = item.get("put_options", {}) or {}
                
                ce_mkt = call_opt.get("market_data", {}) or {}
                pe_mkt = put_opt.get("market_data", {}) or {}
                
                ce_oi = int(ce_mkt.get("oi") or 0)
                pe_oi = int(pe_mkt.get("oi") or 0)
                ce_ltp = float(ce_mkt.get("ltp") or 0.0)
                pe_ltp = float(pe_mkt.get("ltp") or 0.0)
                
                # डेटाबेस मधून दिवसभरातली पहिली OI व्हॅल्यू तपासणे (Baseline)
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
                
                # Change in OI स्वतः कॅल्क्युलेट करणे
                ce_chg = ce_oi - init_ce
                pe_chg = pe_oi - init_pe
                diff = pe_chg - ce_chg
                
                dom = "🟢 Bulls" if diff > 0 else ("🔴 Bears" if diff < 0 else "⚪ Neutral")
                
                chain_data.append({
                    "CE Chg OI": ce_chg,
                    "CE Total OI": ce_oi,
                    "CE LTP": ce_ltp,
                    "Strike Price": strike,
                    "PE LTP": pe_ltp,
                    "PE Total OI": pe_oi,
                    "PE Chg OI": pe_chg,
                    "Net Diff": diff,
                    "Dominance": dom,
                })
                
        conn.close()
        
        df = pd.DataFrame(chain_data).sort_values("Strike Price").reset_index(drop=True)
        
        st.markdown("---")
        st.subheader("📋 Option Chain & Calculated Change in OI Table")
        st.dataframe(
            df.style.highlight_max(axis=0, color="rgba(0, 230, 118, 0.2)"),
            use_container_width=True,
        )
    else:
        st.error(f"❌ Upstox API Error: {status_msg}")

if auto_refresh:
    time.sleep(30)
    st.rerun()
