import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import time

# १. स्ट्रीमलिट पेज कॉन्फिगरेशन
st.set_page_config(
    page_title="NSE Live Option Chain Terminal",
    page_icon="📈",
    layout="wide"
)

st.title("📈 NSE Live Option Chain Terminal & Signal Engine")

# २. मल्टी-प्रॉक्सी हाय-स्पीड NSE Live Data Fetcher
@st.cache_data(ttl=15)
def fetch_nse_live_data(symbol):
    target_url = f"https://www.nseindia.com/api/option-chain-indices?symbol={symbol}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5"
    }

    # Primary Proxy: corsproxy.io (अत्यंत फास्ट)
    proxy_1 = f"https://corsproxy.io/?{requests.utils.quote(target_url)}"
    try:
        res = requests.get(proxy_1, headers=headers, timeout=12)
        if res.status_code == 200:
            data = res.json()
            if 'records' in data and 'underlyingValue' in data['records']:
                return data, "SUCCESS"
    except Exception:
        pass

    # Secondary Backup Proxy
    proxy_2 = f"https://api.allorigins.win/raw?url={requests.utils.quote(target_url)}"
    try:
        res = requests.get(proxy_2, headers=headers, timeout=12)
        if res.status_code == 200:
            data = res.json()
            if 'records' in data and 'underlyingValue' in data['records']:
                return data, "SUCCESS"
    except Exception as e:
        return None, str(e)

    return None, "Connection Timeout"

# ३. साईडबार
st.sidebar.header("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (प्रत्येक ३० सेकंद)", value=True)

if st.sidebar.button("🔄 Force Data Refresh"):
    st.cache_data.clear()
    st.rerun()

chain_data = []
tot_call_oi, tot_put_oi = 0, 0
tot_ce_chg_oi, tot_pe_chg_oi = 0, 0
underlying_price = 0

data, status_msg = fetch_nse_live_data(symbol)

if status_msg == "SUCCESS" and data:
    st.sidebar.success("🟢 NSE Live Feed Active!")
    
    underlying_price = data['records']['underlyingValue']
    records = data['records']['data']
    
    step = 50 if symbol == "NIFTY" else 100
    atm_strike = round(underlying_price / step) * step
    min_strike = atm_strike - (10 * step)
    max_strike = atm_strike + (10 * step)
    
    for row in records:
        strike = row.get('strikePrice', 0)
        
        if min_strike <= strike <= max_strike:
            ce = row.get('CE', {})
            pe = row.get('PE', {})
            
            ce_oi = ce.get('openInterest', 0)
            pe_oi = pe.get('openInterest', 0)
            ce_chg = ce.get('changeinOpenInterest', 0)
            pe_chg = pe.get('changeinOpenInterest', 0)
            ce_ltp = ce.get('lastPrice', 0)
            pe_ltp = pe.get('lastPrice', 0)
            
            tot_call_oi += ce_oi
            tot_put_oi += pe_oi
            tot_ce_chg_oi += ce_chg
            tot_pe_chg_oi += pe_chg
            
            diff = pe_chg - ce_chg
            dom = "🟢 Bulls Active" if diff > 0 else ("🔴 Bears Active" if diff < 0 else "⚪ Neutral")
            
            chain_data.append({
                'CE Chg OI': ce_chg,
                'CE Total OI': ce_oi,
                'CE LTP': ce_ltp,
                'Strike Price': strike,
                'PE LTP': pe_ltp,
                'PE Total OI': pe_oi,
                'PE Chg OI': pe_chg,
                'Net Diff (PE - CE Chg)': diff,
                'Dominance': dom
            })
            
    df = pd.DataFrame(chain_data)
    df = df.sort_values('Strike Price').reset_index(drop=True)

    st.metric(label=f"{symbol} चालू किंमत (Spot Price)", value=f"₹{underlying_price:,.2f}")

    # ४. अ‍ॅग्रीगेटेड समरी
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

    # ५. ट्रेडिंग सिग्नल्स
    st.markdown("---")
    st.subheader("🎯 2. ऑटोमॅटेड ट्रेडिंग सिग्नल्स (Extreme PCR Spreads)")

    max_call_strike = df.loc[df['CE Total OI'].idxmax()]['Strike Price'] if len(df) > 0 else 0
    max_put_strike = df.loc[df['PE Total OI'].idxmax()]['Strike Price'] if len(df) > 0 else 0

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

    # ६. ऑप्शन्स टेबल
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

    # ७. व्हिज्युअल चार्ट
    st.markdown("---")
    st.subheader("📈 4. Visual Open Interest Bar Chart")
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df['Strike Price'], y=df['CE Chg OI'], name='Call Change in OI', marker_color='red'))
    fig.add_trace(go.Bar(x=df['Strike Price'], y=df['PE Chg OI'], name='Put Change in OI', marker_color='green'))
    fig.update_layout(barmode='group', xaxis_title="Strike Price", yaxis_title="Change in Open Interest", height=400)

    st.plotly_chart(fig, use_container_width=True)

else:
    st.error(f"❌ NSE डेटा कनेक्ट होऊ शकला नाही: {status_msg}")
    st.info("💡 नेटवर्क ब्लॉक किंवा स्लो स्पीड असू शकते. डाव्या साईडबारमधील 'Force Data Refresh' बटणावर क्लिक करून पहा.")

if auto_refresh:
    time.sleep(30)
    st.rerun()
