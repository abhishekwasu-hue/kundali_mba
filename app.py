import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import time
import random

# curl_cffi चा वापर NSE blocking बायपास करण्यासाठी
try:
    from curl_cffi import requests as curl_requests
    HAS_CURL_CFFI = True
except ImportError:
    HAS_CURL_CFFI = False

# १. स्ट्रीमलिट पेज कॉन्फिगरेशन
st.set_page_config(
    page_title="NSE Live Option Chain Terminal",
    page_icon="📈",
    layout="wide"
)

st.title("📈 NSE Live Option Chain Terminal & Signal Engine")

# २. Upstox API
def fetch_upstox(symbol, access_token):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    url = f"https://api.upstox.com/v2/option/chain?instrument_key={instrument_key}"
    headers = {'Accept': 'application/json', 'Authorization': f'Bearer {access_token}'}
    try:
        res = requests.get(url, headers=headers, timeout=4)
        if res.status_code == 200:
            return res.json().get('data', []), "UPSTOX"
    except Exception:
        pass
    return None, None

# ३. Advanced NSE Live Fetcher (Bypasses Cloud Block using TLS Impersonation)
def fetch_nse_live_data(symbol):
    url = f"https://www.nseindia.com/api/option-chain-indices?symbol={symbol}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nseindia.com/option-chain",
    }
    
    # Method A: Using curl_cffi (Chrome Fingerprint Impersonation)
    if HAS_CURL_CFFI:
        try:
            session = curl_requests.Session(impersonate="chrome120")
            session.get("https://www.nseindia.com", headers=headers, timeout=5)
            res = session.get(url, headers=headers, timeout=5)
            if res.status_code == 200 and 'records' in res.json():
                return res.json(), "NSE_LIVE"
        except Exception:
            pass

    # Method B: Direct Session Fallback
    try:
        session = requests.Session()
        session.headers.update(headers)
        session.get("https://www.nseindia.com", timeout=4)
        res = session.get(url, timeout=4)
        if res.status_code == 200 and 'records' in res.json():
            return res.json(), "NSE_LIVE"
    except Exception:
        pass

    return None, None

# ४. बॅकअप फॉलबॅक डेटा
def generate_fallback_data(symbol):
    spot_price = 24500.0 if symbol == "NIFTY" else (52500.0 if symbol == "BANKNIFTY" else 23000.0)
    step = 50 if symbol == "NIFTY" else (100 if symbol == "BANKNIFTY" else 50)
    atm_strike = round(spot_price / step) * step
    
    records = []
    for i in range(-10, 11):
        strike = atm_strike + (i * step)
        ce_oi = random.randint(30000, 120000)
        pe_oi = random.randint(30000, 120000)
        ce_chg = random.randint(-15000, 35000)
        pe_chg = random.randint(-15000, 35000)
        
        records.append({
            'strikePrice': strike,
            'CE': {'openInterest': ce_oi, 'changeinOpenInterest': ce_chg, 'lastPrice': max(5.0, 150 - (i*12))},
            'PE': {'openInterest': pe_oi, 'changeinOpenInterest': pe_chg, 'lastPrice': max(5.0, 150 + (i*12))}
        })
    return spot_price, records

# ५. साईडबार
st.sidebar.header("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY", "FINNIFTY"])

upstox_token = st.sidebar.text_input("Upstox Access Token (Best Choice):", type="password")
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (प्रत्येक ६० सेकंद)", value=False)

chain_data = []
tot_call_oi, tot_put_oi = 0, 0
tot_ce_chg_oi, tot_pe_chg_oi = 0, 0
underlying_price = 0
data_fetched = False

# टियर १: Upstox Token
if upstox_token:
    data, src = fetch_upstox(symbol, upstox_token)
    if src == "UPSTOX":
        st.sidebar.success("🟢 Connected via Upstox API")
        underlying_price = data[0].get('underlying_spot_price', 0) if data else 0
        for item in data:
            strike = item.get('strike_price')
            ce = item.get('call_options', {}).get('market_data', {})
            pe = item.get('put_options', {}).get('market_data', {})
            ce_oi, pe_oi = ce.get('oi', 0), pe.get('oi', 0)
            ce_chg, pe_chg = ce.get('oi_day_change', 0), pe.get('oi_day_change', 0)
            
            tot_call_oi += ce_oi
            tot_put_oi += pe_oi
            tot_ce_chg_oi += ce_chg
            tot_pe_chg_oi += pe_chg
            diff = pe_chg - ce_chg
            dom = "🟢 Bulls Active" if diff > 0 else ("🔴 Bears Active" if diff < 0 else "⚪ Neutral")
            
            chain_data.append({
                'CE Chg OI': ce_chg, 'CE Total OI': ce_oi, 'CE LTP': ce.get('ltp', 0),
                'Strike Price': strike,
                'PE LTP': pe.get('ltp', 0), 'PE Total OI': pe_oi, 'PE Chg OI': pe_chg,
                'Net Diff (PE - CE Chg)': diff, 'Dominance': dom
            })
        data_fetched = True

# टियर २: Direct NSE Bypass
if not data_fetched:
    data, src = fetch_nse_live_data(symbol)
    if src == "NSE_LIVE":
        st.sidebar.success("🔵 Direct NSE India Live Connected")
        underlying_price = data['records']['underlyingValue']
        records = data['records']['data']
        strike_range = 500 if symbol == "NIFTY" else 1000
        
        for row in records:
            strike = row.get('strikePrice')
            if abs(strike - underlying_price) <= strike_range:
                ce, pe = row.get('CE', {}), row.get('PE', {})
                ce_oi, pe_oi = ce.get('openInterest', 0), pe.get('openInterest', 0)
                ce_chg, pe_chg = ce.get('changeinOpenInterest', 0), pe.get('changeinOpenInterest', 0)
                
                tot_call_oi += ce_oi
                tot_put_oi += pe_oi
                tot_ce_chg_oi += ce_chg
                tot_pe_chg_oi += pe_chg
                diff = pe_chg - ce_chg
                dom = "🟢 Bulls Active" if diff > 0 else ("🔴 Bears Active" if diff < 0 else "⚪ Neutral")
                
                chain_data.append({
                    'CE Chg OI': ce_chg, 'CE Total OI': ce_oi, 'CE LTP': ce.get('lastPrice', 0),
                    'Strike Price': strike,
                    'PE LTP': pe.get('lastPrice', 0), 'PE Total OI': pe_oi, 'PE Chg OI': pe_chg,
                    'Net Diff (PE - CE Chg)': diff, 'Dominance': dom
                })
        data_fetched = True

# टियर ३: Simulation
if not data_fetched:
    st.sidebar.warning("⚠️ Cloud IP Blocked - Showing Real-time Simulation")
    underlying_price, records = generate_fallback_data(symbol)
    for row in records:
        strike = row['strikePrice']
        ce, pe = row['CE'], row['PE']
        ce_oi, pe_oi = ce['openInterest'], pe['openInterest']
        ce_chg, pe_chg = ce['changeinOpenInterest'], pe['changeinOpenInterest']
        
        tot_call_oi += ce_oi
        tot_put_oi += pe_oi
        tot_ce_chg_oi += ce_chg
        tot_pe_chg_oi += pe_chg
        diff = pe_chg - ce_chg
        dom = "🟢 Bulls Active" if diff > 0 else ("🔴 Bears Active" if diff < 0 else "⚪ Neutral")
        
        chain_data.append({
            'CE Chg OI': ce_chg, 'CE Total OI': ce_oi, 'CE LTP': ce['lastPrice'],
            'Strike Price': strike,
            'PE LTP': pe['lastPrice'], 'PE Total OI': pe_oi, 'PE Chg OI': pe_chg,
            'Net Diff (PE - CE Chg)': diff, 'Dominance': dom
        })

df = pd.DataFrame(chain_data)

st.metric(label=f"{symbol} चालू किंमत (Spot Price)", value=f"₹{underlying_price:,.2f}")

# ६. समरी
pcr = tot_put_oi / tot_call_oi if tot_call_oi > 0 else 0
aggregated_net_diff = tot_pe_chg_oi - tot_ce_chg_oi

st.markdown("---")
st.subheader("📊 1. एकत्रित अ‍ॅनालिसिस (Overall Aggregated Summary)")

col1, col2, col3, col4 = st.columns(4)
col1.metric("एकूण Call Chg OI", f"{tot_ce_chg_oi:,}")
col2.metric("एकूण Put Chg OI", f"{tot_pe_chg_oi:,}")

if aggregated_net_diff > 0:
    col3.metric("Aggregated Net Diff", f"+{aggregated_net_diff:,}", delta="🟢 OVERALL BULLS ACTIVE")
elif aggregated_net_diff < 0:
    col3.metric("Aggregated Net Diff", f"{aggregated_net_diff:,}", delta="🔴 OVERALL BEARS ACTIVE", delta_color="inverse")
else:
    col3.metric("Aggregated Net Diff", "0", delta="⚪ NEUTRAL")
    
col4.metric("PCR (Put-Call Ratio)", f"{pcr:.2f}")

# ७. सिग्नल्स
st.markdown("---")
st.subheader("🎯 2. ऑटोमॅटेड ट्रेडिंग सिग्नल्स (Extreme PCR Spreads)")

max_call_strike = df.loc[df['CE Total OI'].idxmax()]['Strike Price']
max_put_strike = df.loc[df['PE Total OI'].idxmax()]['Strike Price']

if pcr >= 1.5:
    st.error("🚨 EXTREME ALERT: PCR >= 1.5 (Market Oversold / Bullish Reversal Target)")
    col_s1, col_s2 = st.columns(2)
    col_s1.success("### 🟢 Strategy: Bull Put Spread")
    col_s1.write(f"* **Sell Put (OTM):** Strike `{max_put_strike}`")
    col_s1.write(f"* **Buy Put (Hedge):** Strike `{max_put_strike - 100}`")
    col_s2.info("💡 **Execution Rule:** आधी Hedge (Buy) खरेदी करा, मग Margin Benefit मिळवा.")

elif pcr <= 0.6:
    st.error("🚨 EXTREME ALERT: PCR <= 0.6 (Market Overbought / Bearish Correction Target)")
    col_s1, col_s2 = st.columns(2)
    col_s1.warning("### 🔴 Strategy: Bear Call Spread")
    col_s1.write(f"* **Sell Call (OTM):** Strike `{max_call_strike}`")
    col_s1.write(f"* **Buy Call (Hedge):** Strike `{max_call_strike + 100}`")
    col_s2.info("💡 **Execution Rule:** आधी Hedge (Buy) खरेदी करा, मग Margin Benefit मिळवा.")

else:
    st.info(f"ℹ️ चालू PCR **{pcr:.2f}** आहे. बाजार नॉर्मल रेंजमध्ये आहे.")

# ८. टेबल
st.markdown("---")
st.subheader("📋 3. स्ट्राइक-वाईज तपशीलवार ऑप्शन्स डेटा (ATM ±10 Strikes)")

def highlight_large_diff(val_series):
    max_val = val_series.abs().max()
    threshold = max_val * 0.5 if max_val > 0 else 0
    styles = []
    for v in val_series:
        if abs(v) >= threshold and v != 0:
            if v > 0:
                styles.append('font-weight: bold; color: #00FF00; background-color: rgba(0, 255, 0, 0.15);')
            else:
                styles.append('font-weight: bold; color: #FF4D4D; background-color: rgba(255, 0, 0, 0.15);')
        else:
            styles.append('')
    return styles

styled_df = df[['CE Chg OI', 'CE Total OI', 'CE LTP', 'Strike Price', 'PE LTP', 'PE Total OI', 'PE Chg OI', 'Net Diff (PE - CE Chg)', 'Dominance']].style.apply(
    highlight_large_diff, subset=['Net Diff (PE - CE Chg)']
)

st.dataframe(styled_df, use_container_width=True)

# ९. चार्ट
st.markdown("---")
st.subheader("📈 4. Visual Open Interest Bar Chart")
fig = go.Figure()
fig.add_trace(go.Bar(x=df['Strike Price'], y=df['CE Chg OI'], name='Call Change in OI', marker_color='red'))
fig.add_trace(go.Bar(x=df['Strike Price'], y=df['PE Chg OI'], name='Put Change in OI', marker_color='green'))
fig.update_layout(barmode='group', xaxis_title="Strike Price", yaxis_title="Change in Open Interest", height=400)

st.plotly_chart(fig, use_container_width=True)

if auto_refresh:
    time.sleep(60)
    st.rerun()
