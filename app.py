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






# --- ४. FETCH HISTORICAL / MULTI-YEAR CANDLES ENGINE ---
# --- ४. FETCH HISTORICAL / MULTI-YEAR CANDLES ENGINE (SQLite Cached) ---
def fetch_candles(access_token, symbol, current_spot, interval="15minute"):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    
    # आधी डेटाबेसमध्ये डेटा उपलब्ध आहे का ते तपासा (मागील ३ वर्षे म्हणजेच १०९५ दिवस)
    db_df = load_candles_from_db(symbol, interval)
    
    # जर डेटाबेस रिकामा असेल किंवा आजचा ताजा डेटा नसेल तरच API वरून ३ वर्षांचा डेटा फेच करा
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    needs_fetch = True
    
    if not db_df.empty:
        db_df["timestamp"] = pd.to_datetime(db_df["timestamp"])
        max_db_date = db_df["timestamp"].max().strftime("%Y-%m-%d")
        # जर डेटाबेसमध्ये आजचाच किंवा कालचा डेटा असेल, तर API कॉल करायची गरज नाही (फास्ट लोडिंग)
        if max_db_date >= (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d"):
            needs_fetch = False

    if needs_fetch:
        to_date = today_str
        from_date = (datetime.date.today() - datetime.timedelta(days=1095)).strftime("%Y-%m-%d") # ३ वर्षांचा डेटा
        
        url = f"https://api.upstox.com/v2/historical-candle/{requests.utils.quote(instrument_key)}/{interval}/{to_date}/{from_date}"
        headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token.strip()}"}
        
        try:
            res = requests.get(url, headers=headers, timeout=15)
            if res.status_code == 200:
                data = res.json().get("data", {}).get("candles", [])
                if data:
                    api_df = pd.DataFrame(data, columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
                    api_df["timestamp"] = pd.to_datetime(api_df["timestamp"])
                    api_df = api_df.sort_values("timestamp").reset_index(drop=True)
                    
                    # डेटा थेट SQLite मध्ये सेव्ह करा
                    save_candles_to_db(symbol, interval, api_df)
                    db_df = load_candles_from_db(symbol, interval)
        except Exception:
            pass

    # जर तरीही डेटा मिळाला नाही तर डमी डेटाऐवजी सुरक्षित खाली फ्रेम ठेवा
    if db_df.empty:
        db_df = pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume", "oi"])
    else:
        db_df = db_df.sort_values("timestamp").reset_index(drop=True)
        db_df["vwap"] = calculate_vwap(db_df)
        db_df["rsi"] = calculate_rsi(db_df)

    return db_df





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

# --- ६. साईडबार सेटिंग्ज ---
st.sidebar.title("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])

# --- नवीन टाइमफ्रेम निवडण्याची सुविधा ---
timeframe_option = st.sidebar.selectbox(
    "चार्ट टाईमफ्रेम (Timeframe):",
    ["1minute", "5minute", "15minute", "30minute", "day"],
    index=2
)

secrets_token = ""
if "upstox" in st.secrets and "access_token" in st.secrets["upstox"]:
    secrets_token = st.secrets["upstox"]["access_token"]

token_input = st.sidebar.text_input("Upstox Access Token:", value=secrets_token, type="password")
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (5 Minutes)", value=True)

# --- ७. मुख्य डॅशबोर्ड लॉजिक ---
if token_input.strip():
    raw_chain, status_msg = fetch_upstox_option_chain(token_input, symbol)
    
    if status_msg == "SUCCESS" and raw_chain:
        underlying_price = raw_chain[0].get("underlying_spot_price", 0) if raw_chain else 0
        step = 50 if symbol == "NIFTY" else 100
        atm_strike = round(underlying_price / step) * step if underlying_price > 0 else 0
        
        st.title(f"📈 Upstox Option Terminal ({symbol})")
        st.metric(label=f"{symbol} Spot Price", value=f"₹{underlying_price:,.2f}")
        
        # निवडलेल्या टाइमफ्रेमनुसार डेटा फेच करणे
        df_candles = fetch_candles(token_input, symbol, underlying_price, interval=timeframe_option)
        
        st.markdown("---")
        st.subheader(f"📊 {symbol} TradingView Style Chart ({timeframe_option})")
        
       
        
        
        
        
        
        
       # --- ट्रेडिंगव्यू प्रो-चार्ट स्ट्रक्चर (Price Action, Volume & RSI) ---
        fig = make_subplots(
            rows=3, cols=1, 
            shared_xaxes=True, 
            vertical_spacing=0.02, 
            subplot_titles=(f"{symbol} Price Action & VWAP", "Volume", "RSI (14)"), 
            row_heights=[0.60, 0.15, 0.25]
        )
        
        # १. कॅन्डलस्टिक (TradingView Standard Colors: Green & Red)
        fig.add_trace(go.Candlestick(
            x=df_candles["timestamp"], 
            open=df_candles["open"], 
            high=df_candles["high"], 
            low=df_candles["low"], 
            close=df_candles["close"], 
            name="Price", 
            increasing_line_color="#089981", 
            decreasing_line_color="#F23645", 
            increasing_fillcolor="#089981", 
            decreasing_fillcolor="#F23645"
        ), row=1, col=1)
        
        # २. VWAP लाइन
        fig.add_trace(go.Scatter(
            x=df_candles["timestamp"], 
            y=df_candles["vwap"], 
            mode="lines", 
            name="VWAP", 
            line=dict(color="#2962FF", width=2)
        ), row=1, col=1)
        
        # ३. वॉल्यूम बार्स (Row 2)
        colors = ['#089981' if cl >= op else '#F23645' for cl, op in zip(df_candles["close"], df_candles["open"])]
        fig.add_trace(go.Bar(
            x=df_candles["timestamp"], 
            y=df_candles["volume"], 
            name="Volume", 
            marker_color=colors,
            opacity=0.8
        ), row=2, col=1)
        
        # ४. RSI इंडिकेटर (Row 3)
        fig.add_trace(go.Scatter(
            x=df_candles["timestamp"], 
            y=df_candles["rsi"], 
            mode="lines", 
            name="RSI", 
            line=dict(color="#7e57c2", width=1.8)
        ), row=3, col=1)
        
        # RSI ओव्हरबॉट / ओव्हरसोल्ड रेषा (70/30)
        fig.add_hline(y=70, line_dash="dash", line_color="#F23645", row=3, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="#089981", row=3, col=1)
        
        # ५. ट्रेडिंगव्यू डार्क थीम लेआउट आणि ग्रिड सेटिंग्स
        fig.update_layout(
            template="plotly_dark", 
            height=750, 
            xaxis_rangeslider_visible=False,  
            paper_bgcolor="#131722", 
            plot_bgcolor="#131722", 
            margin=dict(l=10, r=50, t=30, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        # ग्रिड लाईन्स आणि अ‍ॅक्सिस स्टाईल
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor="#1e222d", zeroline=False)
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor="#1e222d", side="right", zeroline=False)
        
        st.plotly_chart(fig, use_container_width=True)
        
       
        
        
        
        
        # --- डेटाबेस बेसलाइनवरून OI Change कॅल्क्युलेट करणे ---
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
        
    else:
        st.error(f"❌ Upstox API Error: {status_msg}")

if auto_refresh:
    time.sleep(300)
    st.rerun()
