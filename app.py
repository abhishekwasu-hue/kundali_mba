import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
import datetime
import time
import os

# --- १. पेज कॉन्फिगरेशन आणि CSS ---
st.set_page_config(
    page_title="Upstox Option Terminal Pro (1-Yr S&R)",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
<style>
    .stApp { background-color: #131722; color: #d1d4dc; }
    .stMetric { background-color: #1e222d; padding: 12px; border-radius: 6px; border: 1px solid #2a2e3d; }
    .signal-bull { background-color: rgba(0, 230, 118, 0.15); border: 2px solid #00E676; padding: 15px; border-radius: 8px; color: #00E676; }
    .signal-bear { background-color: rgba(255, 23, 68, 0.15); border: 2px solid #FF1744; padding: 15px; border-radius: 8px; color: #FF1744; }
    .signal-condor { background-color: rgba(156, 39, 176, 0.15); border: 2px solid #E040FB; padding: 15px; border-radius: 8px; color: #E040FB; }
    .sr-box { background-color: #1e222d; padding: 15px; border-radius: 8px; border: 1px solid #2a2e3d; margin-bottom: 15px; }
</style>
""", unsafe_allow_html=True)

# --- २. SQLITE DATABASE SETUP (1 YEAR DATA RETENTION) ---
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DB_PATH = os.path.join(DATA_DIR, "historical_data.db")

def init_sqlite_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Baseline Change in OI Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS day_baseline_oi (
            symbol TEXT, strike REAL, trade_date TEXT,
            initial_ce_oi INTEGER, initial_pe_oi INTEGER,
            PRIMARY KEY (symbol, strike, trade_date)
        )
    ''')
    # Historical Candles Table (Intraday & Daily)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historical_candles (
            symbol TEXT, interval TEXT, timestamp TEXT, open REAL, high REAL,
            low REAL, close REAL, volume INTEGER, oi INTEGER,
            PRIMARY KEY (symbol, interval, timestamp)
        )
    ''')
    conn.commit()
    conn.close()

init_sqlite_db()

def save_candles_to_db(symbol, interval, df):
    if df.empty:
        return
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    for _, row in df.iterrows():
        ts_str = str(row['timestamp'])
        cursor.execute('''
            INSERT OR REPLACE INTO historical_candles 
            (symbol, interval, timestamp, open, high, low, close, volume, oi)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (symbol, interval, ts_str, float(row['open']), float(row['high']), 
              float(row['low']), float(row['close']), int(row.get('volume', 0)), int(row.get('oi', 0))))
    conn.commit()
    conn.close()

def load_candles_from_db(symbol, interval):
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT timestamp, open, high, low, close, volume, oi FROM historical_candles WHERE symbol=? AND interval=? ORDER BY timestamp ASC"
    df = pd.read_sql_query(query, conn, params=(symbol, interval))
    conn.close()
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def get_day_baseline_chg_oi(symbol, strike, current_ce_oi, current_pe_oi, api_ce_chg, api_pe_chg):
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT initial_ce_oi, initial_pe_oi FROM day_baseline_oi WHERE symbol=? AND strike=? AND trade_date=?', (symbol, strike, today_str))
    row = cursor.fetchone()
    
    if row is None:
        cursor.execute('INSERT INTO day_baseline_oi VALUES (?, ?, ?, ?, ?)', (symbol, strike, today_str, current_ce_oi, current_pe_oi))
        conn.commit()
        init_ce_oi, init_pe_oi = current_ce_oi, current_pe_oi
    else:
        init_ce_oi, init_pe_oi = row[0], row[1]
    conn.close()

    ce_chg = api_ce_chg if api_ce_chg != 0 else (current_ce_oi - init_ce_oi)
    pe_chg = api_pe_chg if api_pe_chg != 0 else (current_pe_oi - init_pe_oi)
    return int(ce_chg), int(pe_chg)

# --- ३. TECHNICAL INDICATORS & S&R CALCULATOR ---
def calculate_vwap(df):
    tp = (df['high'] + df['low'] + df['close']) / 3
    vol = df['volume'].replace(0, 1)
    return (tp * vol).cumsum() / vol.cumsum()

def calculate_rsi(df, period=14):
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period, min_periods=1).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period, min_periods=1).mean()
    rs = gain / loss.replace(0, 1e-10)
    return 100 - (100 / (1 + rs))

def calculate_support_resistance(df_daily):
    """१२ महिन्यांच्या डेली डेटावरून Major Support आणि Resistance काढणे"""
    if df_daily.empty:
        return {}
    
    # 52-Week High & Low
    high_52w = df_daily['high'].max()
    low_52w = df_daily['low'].min()
    
    # Recent 20-Day High & Low (Monthly Pivot)
    df_20 = df_daily.tail(20)
    res_20d = df_20['high'].max()
    sup_20d = df_20['low'].min()
    
    # Pivot Point Calculation (based on last closed candle)
    last_candle = df_daily.iloc[-1]
    pivot = (last_candle['high'] + last_candle['low'] + last_candle['close']) / 3
    r1 = (2 * pivot) - last_candle['low']
    s1 = (2 * pivot) - last_candle['high']
    
    return {
        'high_52w': high_52w,
        'low_52w': low_52w,
        'res_20d': res_20d,
        'sup_20d': sup_20d,
        'pivot': pivot,
        'r1': r1,
        's1': s1
    }

# --- ४. API FETCHERS WITH 1-YEAR HISTORICAL SYNC ---
def sync_1year_daily_candles(access_token, symbol):
    """Upstox API वरून मागील ३६५ दिवसांचा Daily Data डेटाबेसमध्ये सेव्ह करणे"""
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    from_date_str = (datetime.date.today() - datetime.timedelta(days=365)).strftime("%Y-%m-%d")
    
    url = f"https://api.upstox.com/v2/historical-candle/{requests.utils.quote(instrument_key)}/day/{today_str}/{from_date_str}"
    headers = {'Accept': 'application/json', 'Authorization': f'Bearer {access_token.strip()}'}
    
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code == 200:
            data = res.json().get('data', {}).get('candles', [])
            if data:
                df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'oi'])
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df = df.sort_values('timestamp').reset_index(drop=True)
                save_candles_to_db(symbol, "day", df)
    except Exception:
        pass

def fetch_candles(access_token, symbol):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    
    # Intraday 15-Minute Data Fetching
    url = f"https://api.upstox.com/v2/historical-candle/{requests.utils.quote(instrument_key)}/15minute/{today_str}"
    headers = {'Accept': 'application/json', 'Authorization': f'Bearer {access_token.strip()}'}
    
    api_df = pd.DataFrame()
    try:
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            data = res.json().get('data', {}).get('candles', [])
            if data:
                api_df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'oi'])
                api_df['timestamp'] = pd.to_datetime(api_df['timestamp'])
                api_df = api_df.sort_values('timestamp').reset_index(drop=True)
                save_candles_to_db(symbol, "15min", api_df)
    except Exception:
        pass

    # Read from SQLite Database
    df_15m = api_df if not api_df.empty else load_candles_from_db(symbol, "15min")
    df_daily = load_candles_from_db(symbol, "day")
    
    if not df_15m.empty:
        df_15m = df_15m.sort_values('timestamp').reset_index(drop=True)
        df_15m['vwap'] = calculate_vwap(df_15m)
        df_15m['rsi'] = calculate_rsi(df_15m)
    
    return df_15m, df_daily

def fetch_upstox_option_chain(access_token, symbol):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    url = f"https://api.upstox.com/v2/option/chain?instrument_key={requests.utils.quote(instrument_key)}&expiry_date=current_week"
    headers = {'Accept': 'application/json', 'Authorization': f'Bearer {access_token.strip()}'}
    try:
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            return res.json().get('data', []), "SUCCESS"
        return None, f"HTTP Error {res.status_code}"
    except Exception as e:
        return None, str(e)

# --- ५. साईडबार ---
st.sidebar.title("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])

secrets_token = ""
if "upstox" in st.secrets and "access_token" in st.secrets["upstox"]:
    secrets_token = st.secrets["upstox"]["access_token"]

token_input = st.sidebar.text_input("Upstox Access Token:", value=secrets_token, type="password")

if st.sidebar.button("🔄 Sync 1-Year Historical Data"):
    if token_input.strip():
        sync_1year_daily_candles(token_input, symbol)
        st.sidebar.success("✅ १२ महिन्यांचा डेटा सेव्ह झाला!")

auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (३० सेकंद)", value=True)

# --- ६. मुख्य ॲप्लिकेशन ---
if token_input.strip():
    # Sync 1 year data once if db is empty
    df_daily_check = load_candles_from_db(symbol, "day")
    if df_daily_check.empty:
        sync_1year_daily_candles(token_input, symbol)

    raw_chain, status_msg = fetch_upstox_option_chain(token_input, symbol)
    df_15m, df_daily = fetch_candles(token_input, symbol)

    if status_msg == "SUCCESS" and raw_chain:
        underlying_price = raw_chain[0].get('underlying_spot_price', 0) if raw_chain else 0
        step = 50 if symbol == "NIFTY" else 100
        atm_strike = round(underlying_price / step) * step if underlying_price > 0 else 0

        tot_call_oi, tot_put_oi = 0, 0
        tot_ce_chg_oi, tot_pe_chg_oi = 0, 0
        chain_data = []

        for item in raw_chain:
            strike = item.get('strike_price', 0)
            if (atm_strike - 10 * step) <= strike <= (atm_strike + 10 * step):
                call_opt = item.get('call_options', {}) or {}
                put_opt = item.get('put_options', {}) or {}
                ce_mkt = call_opt.get('market_data', {}) or {}
                pe_mkt = put_opt.get('market_data', {}) or {}

                ce_oi = int(ce_mkt.get('oi') or 0)
                pe_oi = int(pe_mkt.get('oi') or 0)
                ce_ltp = float(ce_mkt.get('ltp') or 0.0)
                pe_ltp = float(pe_mkt.get('ltp') or 0.0)
                api_ce_chg = int(ce_mkt.get('oi_day_change') or 0)
                api_pe_chg = int(pe_mkt.get('oi_day_change') or 0)

                ce_chg, pe_chg = get_day_baseline_chg_oi(symbol, strike, ce_oi, pe_oi, api_ce_chg, api_pe_chg)
                
                tot_call_oi += ce_oi
                tot_put_oi += pe_oi
                tot_ce_chg_oi += ce_chg
                tot_pe_chg_oi += pe_chg
                diff = pe_chg - ce_chg
                dom = "🟢 Bulls Active" if diff > 0 else ("🔴 Bears Active" if diff < 0 else "⚪ Neutral")

                chain_data.append({
                    'CE Chg OI': int(ce_chg), 
                    'CE Total OI': int(ce_oi), 
                    'CE LTP': float(ce_ltp),
                    'Strike Price': float(strike),
                    'PE LTP': float(pe_ltp), 
                    'PE Total OI': int(pe_oi), 
                    'PE Chg OI': int(pe_chg),
                    'Net Diff (PE - CE Chg)': int(diff), 
                    'Dominance': dom
                })

        df = pd.DataFrame(chain_data).sort_values('Strike Price').reset_index(drop=True)

        st.title(f"📈 Upstox Option Terminal ({symbol})")
        st.metric(label=f"{symbol} चालू किंमत (Spot Price)", value=f"₹{underlying_price:,.2f}")

        # ६.१ Support & Resistance Levels (12-Month Historical Analysis)
        st.markdown("---")
        st.subheader("🏛️ 1. १२ महिन्यांचा Support & Resistance Analysis")
        sr = calculate_support_resistance(df_daily)
        if sr:
            col_s1, col_s2, col_s3, col_s4 = st.columns(4)
            col_s1.metric("🔴 52-Week High (Major Res)", f"₹{sr['high_52w']:,.2f}")
            col_s2.metric("🔴 20-Day Resistance (R1)", f"₹{sr['res_20d']:,.2f}")
            col_s3.metric("🟢 20-Day Support (S1)", f"₹{sr['sup_20d']:,.2f}")
            col_s4.metric("🟢 52-Week Low (Major Sup)", f"₹{sr['low_52w']:,.2f}")
        else:
            st.info("💡 डेटाबेसमध्ये १२ महिन्यांचा डेटा सिंक्रोनाईझ करण्यासाठी साईडबारमधील 'Sync 1-Year Historical Data' बटणावर क्लिक करा.")

        # ६.२ Technical Chart (Candle Chart)
        st.markdown("---")
        st.subheader(f"📊 2. {symbol} Technical Chart (15-Min)")
        if not df_15m.empty:
            fig = make_subplots(
                rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03,
                subplot_titles=(f'{symbol} - Spot Price & VWAP', 'RSI (14 Momentum)'),
                row_heights=[0.7, 0.3]
            )
            fig.add_trace(go.Candlestick(
                x=df_15m['timestamp'], open=df_15m['open'], high=df_15m['high'],
                low=df_15m['low'], close=df_15m['close'], name='Price',
                increasing_line_color='#26a69a', decreasing_line_color='#ef5350'
            ), row=1, col=1)

            fig.add_trace(go.Scatter(
                x=df_15m['timestamp'], y=df_15m['vwap'], mode='lines',
                name='VWAP', line=dict(color='#FFD700', width=2)
            ), row=1, col=1)

            # Major Resistance & Support Lines on Chart
            if sr:
                fig.add_hline(y=sr['res_20d'], line_dash="dash", line_color="#FF1744", annotation_text="20D Res", row=1, col=1)
                fig.add_hline(y=sr['sup_20d'], line_dash="dash", line_color="#00E676", annotation_text="20D Sup", row=1, col=1)

            fig.add_trace(go.Scatter(
                x=df_15m['timestamp'], y=df_15m['rsi'], mode='lines',
                name='RSI', line=dict(color='#2962FF', width=2)
            ), row=2, col=1)

            fig.add_hline(y=70, line_dash="dash", line_color="#ef5350", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="#26a69a", row=2, col=1)

            fig.update_layout(
                template="plotly_dark", height=450, xaxis_rangeslider_visible=False,
                paper_bgcolor='#131722', plot_bgcolor='#1e222d', margin=dict(l=10, r=10, t=30, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

        # ६.३ स्ट्राइक-वाईज ऑप्शन्स डेटा
        st.markdown("---")
        st.subheader("📋 3. स्ट्राइक-वाईज ऑप्शन्स डेटा")

        cols = ['CE Chg OI', 'CE Total OI', 'CE LTP', 'Strike Price', 'PE LTP', 'PE Total OI', 'PE Chg OI', 'Net Diff (PE - CE Chg)', 'Dominance']

        table_html = """
        <style>
        .custom-table { width: 100%; border-collapse: collapse; font-family: Arial, sans-serif; margin-top: 10px; }
        .custom-table th { background-color: #1e222d; color: #ffffff; font-size: 22px !important; font-weight: bold; padding: 14px 10px; border: 1px solid #363c4e; text-align: center; }
        .custom-table td { font-size: 22px !important; font-weight: bold; padding: 12px 10px; border: 1px solid #2a2e3d; text-align: center; color: #e0e0e0; }
        .atm-row td { background-color: #FFD700 !important; color: #000000 !important; font-size: 26px !important; font-weight: 900 !important; }
        .bull-diff { color: #00FF00 !important; background-color: rgba(0, 255, 0, 0.15); }
        .bear-diff { color: #FF4D4D !important; background-color: rgba(255, 0, 0, 0.15); }
        </style>
        <table class="custom-table">
        <thead><tr>
        """

        for c in cols:
            table_html += f"<th>{c}</th>"
        table_html += "</tr><thead><tbody>"

        max_val = df['Net Diff (PE - CE Chg)'].abs().max() if len(df) > 0 else 0
        threshold = max_val * 0.5 if max_val > 0 else 0

        for _, row in df.iterrows():
            is_atm = (row['Strike Price'] == atm_strike)
            row_class = ' class="atm-row"' if is_atm else ''
            table_html += f"<tr{row_class}>"
            for c in cols:
                val = row[c]
                cell_style = ""
                if not is_atm and c == 'Net Diff (PE - CE Chg)' and abs(val) >= threshold and val != 0:
                    cell_style = ' class="bull-diff"' if val > 0 else ' class="bear-diff"'
                if isinstance(val, float):
                    formatted_val = f"{val:,.2f}" if c in ['CE LTP', 'PE LTP', 'Strike Price'] else f"{int(val):,}"
                elif isinstance(val, int):
                    formatted_val = f"{val:,}"
                else:
                    formatted_val = str(val)
                table_html += f"<td{cell_style}>{formatted_val}</td>"
            table_html += "</tr>"
        table_html += "</tbody></table>"

        st.markdown(table_html, unsafe_allow_html=True)

if auto_refresh:
    time.sleep(30)
    st.rerun()
