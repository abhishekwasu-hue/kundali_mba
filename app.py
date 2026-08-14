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
        allowed_intervals = ["1minute", "15minute", "30minute", "day"]
        if interval not in allowed_intervals:
            interval = "30minute"

        instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
        encoded_key = urllib.parse.quote(instrument_key, safe="")

        interval_map = {
            "1minute": ("minutes", "1"),
            "15minute": ("minutes", "15"),
            "30minute": ("minutes", "30"),
            "day": ("days", "1"),
        }
        unit, val = interval_map[interval]

        # प्रत्येक इंटरव्हलसाठी एका API कॉलमध्ये सुरक्षितपणे किती दिवस मागवायचे
        # (Upstox v3 अतिशय मोठ्या रेंजसाठी काहीवेळा त्रुटी देतो, म्हणून intraday इंटरव्हल्ससाठी लहान तुकडे)
        chunk_days_map = {"1minute": 30, "15minute": 60, "30minute": 90, "day": lookback_days}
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

# --- ६. साईडबार सेटिंग्ज ---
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
            "पुढील पाईपलाईन स्टेजेस (Market Structure, Break/Pullback/Retest, RSI Divergence, "
            "5M Confirmation, Supply/Demand Zone, India VIX Filter, Strategy Selection, PoP/Hedge/Risk, "
            "Position Sizing, Final A1 Signal) पुढच्या बिल्डमध्ये टप्प्याटप्प्याने जोडले जातील — 🔜 Coming next."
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
                return "color: #089981; font-weight: bold;"
            if "BEARISH" in s and "Weak" not in s:
                return "color: #F23645; font-weight: bold;"
            if "Weakening" in s:
                return "color: #d68a00; font-weight: bold;"
            return "color: #9598a1; font-weight: bold;"

        styled_hist = hist_df.style.map(style_oi_numeric, subset=["Diff", "Δ Diff"]) \
                                    .map(style_oi_signal, subset=["Signal"]) \
                                    .set_properties(**{'font-size': '15px', 'font-weight': 'bold'})

        st.dataframe(styled_hist, use_container_width=True, height=450)

        st.caption(
            "लॉजिक: Diff = Total Put OI − Total Call OI. Diff धन आणि वाढतोय (ΔDiff > 0) → BULLISH. "
            "Diff ऋण आणि आणखी घटतोय (ΔDiff < 0) → BEARISH. दिशा तीच पण गती मंदावली की Weakening दाखवले जाते."
        )

    else:
        st.error(f"❌ Upstox API Error: {status_msg}")

if auto_refresh:
    time.sleep(300)
    st.rerun()
