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

# NSE हेडर्स (कुकीज आणि डेटा एक्सेससाठी)
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br'
}

@st.cache_data(ttl=60)
def fetch_option_chain(symbol):
    url = f"https://www.nseindia.com/api/option-chain-indices?symbol={symbol}"
    session = requests.Session()
    try:
        session.get("https://www.nseindia.com", headers=HEADERS, timeout=10)
        response = session.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        return None

# २. साईडबार - पर्याय
st.sidebar.header("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY", "FINNIFTY"])
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (प्रत्येक ६० सेकंद)", value=False)

# ३. डेटा आणणे आणि प्रोसेस करणे
data = fetch_option_chain(symbol)

if data and 'records' in data:
    underlying_price = data['records']['underlyingValue']
    records = data['records']['data']
    
    st.metric(label=f"{symbol} चालू किंमत (Spot Price)", value=f"₹{underlying_price:,.2f}")
    
    chain_data = []
    tot_call_oi = 0
    tot_put_oi = 0
    tot_ce_chg_oi = 0
    tot_pe_chg_oi = 0
    
    # स्ट्राइक फिल्टर स्टेप (NIFTY साठी 50 ची स्टेप / BANKNIFTY साठी 100 ची स्टेप)
    strike_range = 500 if symbol == "NIFTY" else 1000

    for row in records:
        strike = row.get('strikePrice')
        
        # ATM ± 10 स्ट्राइक्स फिल्टर (एकूण २० स्ट्राइक्स)
        if abs(strike - underlying_price) <= strike_range:
            ce = row.get('CE', {})
            pe = row.get('PE', {})
            
            ce_oi = ce.get('openInterest', 0)
            pe_oi = pe.get('openInterest', 0)
            ce_chg_oi = ce.get('changeinOpenInterest', 0)
            pe_chg_oi = pe.get('changeinOpenInterest', 0)
            
            tot_call_oi += ce_oi
            tot_put_oi += pe_oi
            tot_ce_chg_oi += ce_chg_oi
            tot_pe_chg_oi += pe_chg_oi
            
            # स्ट्राइक-वाईज फरक (Put Chg OI - Call Chg OI)
            strike_net_diff = pe_chg_oi - ce_chg_oi
            
            if strike_net_diff > 0:
                dominance = "🟢 Bulls Active"
            elif strike_net_diff < 0:
                dominance = "🔴 Bears Active"
            else:
                dominance = "⚪ Neutral"
                
            chain_data.append({
                'CE Chg OI': ce_chg_oi,
                'CE Total OI': ce_oi,
                'CE LTP': ce.get('lastPrice', 0),
                'Strike Price': strike,
                'PE LTP': pe.get('lastPrice', 0),
                'PE Total OI': pe_oi,
                'PE Chg OI': pe_chg_oi,
                'Net Diff (PE - CE Chg)': strike_net_diff,
                'Dominance': dominance
            })
            
    df = pd.DataFrame(chain_data)
    
    # ४. PCR आणि Aggregated Difference कॅल्क्युलेशन
    pcr = tot_put_oi / tot_call_oi if tot_call_oi > 0 else 0
    aggregated_net_diff = tot_pe_chg_oi - tot_ce_chg_oi

    # ५. मॅक्रो लेव्हल समरी कार्ड्स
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

    # ६. ट्रेडिंग सिग्नल इंजिन (PCR Extremes Rules)
    st.markdown("---")
    st.subheader("🎯 2. ऑटोमॅटेड ट्रेडिंग सिग्नल्स (PCR Extremes)")
    
    max_call_strike = df.loc[df['CE Total OI'].idxmax()]['Strike Price'] # Resistance
    max_put_strike = df.loc[df['PE Total OI'].idxmax()]['Strike Price']   # Support

    if pcr >= 1.5:
        st.error("🚨 EXTREME ALERT: PCR > 1.5 (Market Oversold / Aggressive Put Writing). Reversal Bounce Expected!")
        col_s1, col_s2 = st.columns(2)
        col_s1.success("### 🟢 Strategy: Bull Put Spread")
        col_s1.write(f"* **Sell Put (OTM):** Strike `{max_put_strike}` (Near Major Support)")
        col_s1.write(f"* **Buy Put (Hedge):** Strike `{max_put_strike - 100}` (Protection)")
        col_s2.info("💡 **Execution Rule:** आधी Hedge (Buy) लेग खरेदी करा, नंतर Sell करा जेणेकरून Margin Benefit मिळेल.")

    elif pcr <= 0.6:
        st.error("🚨 EXTREME ALERT: PCR < 0.6 (Market Overbought / Aggressive Call Writing). Profit Booking Likely!")
        col_s1, col_s2 = st.columns(2)
        col_s1.warning("### 🔴 Strategy: Bear Call Spread")
        col_s1.write(f"* **Sell Call (OTM):** Strike `{max_call_strike}` (Near Major Resistance)")
        col_s1.write(f"* **Buy Call (Hedge):** Strike `{max_call_strike + 100}` (Protection)")
        col_s2.info("💡 **Execution Rule:** आधी Hedge (Buy) लेग खरेदी करा, नंतर Sell करा जेणेकरून Margin Benefit मिळेल.")

    else:
        st.info(f"ℹ️ चालू PCR **{pcr:.2f}** आहे. बाजार सामान्य रेंजमध्ये असून कोणताही Extreme Trend Reversal सिग्नल आलेला नाही.")

    # ७. स्ट्राइक-वाईज डाटा टेबल (२० स्ट्राइक्स)
    st.markdown("---")
    st.subheader("📋 3. स्ट्राइक-वाईज तपशीलवार ऑप्शन्स डेटा (ATM ±10 Strikes)")
    st.dataframe(
        df[['CE Chg OI', 'CE Total OI', 'CE LTP', 'Strike Price', 'PE LTP', 'PE Total OI', 'PE Chg OI', 'Net Diff (PE - CE Chg)', 'Dominance']],
        use_container_width=True
    )

    # ८. चार्ट्स
    st.markdown("---")
    st.subheader("📈 4. विझ्युअल OI तक्ता")
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df['Strike Price'], y=df['CE Chg OI'], name='Call Change in OI', marker_color='red'))
    fig.add_trace(go.Bar(x=df['Strike Price'], y=df['PE Chg OI'], name='Put Change in OI', marker_color='green'))
    fig.update_layout(barmode='group', xaxis_title="Strike Price", yaxis_title="Change in Open Interest", height=400)
    st.plotly_chart(fig, use_container_state_dict=True)

else:
    st.warning("NSE कडून डेटा मिळाला नाही किंवा बाजार बंद आहे. कृपया काही वेळाने पुन्हा प्रयत्न करा.")

if auto_refresh:
    time.sleep(60)
    st.rerun()
