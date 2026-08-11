import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import time
import random

# १. पेज कॉन्फिगरेशन
st.set_page_config(
    page_title="Angel One Live Option Chain Terminal",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Option Chain Terminal & Signal Engine")

# २. साईडबार - Angel One लॉगिन सेटिंग्ज
st.sidebar.header("⚙️ Angel One लॉगिन सेटिंग्ज")

api_key = st.sidebar.text_input("Angel One API Key:", type="password")
client_id = st.sidebar.text_input("Client ID (User ID):")
password = st.sidebar.text_input("Password / PIN:", type="password")
totp_token = st.sidebar.text_input("TOTP Secret Key (किंवा 6-Digit TOTP):", type="password")

symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (प्रत्येक ३० सेकंद)", value=False)

# ३. SmartAPI Session Function
def get_angel_session(api_key, client_id, password, totp_token):
    try:
        from SmartApi import SmartConnect
        import pyotp
        
        smart_api = SmartConnect(api_key=api_key)
        totp = pyotp.TOTP(totp_token).now() if len(totp_token) > 6 else totp_token
        data = smart_api.generateSession(client_id, password, totp)
        if data.get('status'):
            return smart_api, "SUCCESS"
        return None, data.get('message', 'Login Failed')
    except Exception as e:
        return None, str(e)

# ४. डमी/सिम्युलेटेड डेटा जनरेटर (जेव्हा लॉगिन नसेल तेव्हा)
def generate_dummy_data(symbol):
    spot_price = 24450.0 if symbol == "NIFTY" else 52500.0
    step = 50 if symbol == "NIFTY" else 100
    atm = round(spot_price / step) * step
    
    rows = []
    tot_c_oi, tot_p_oi = 0, 0
    tot_c_chg, tot_p_chg = 0, 0
    
    for i in range(-10, 11):
        strike = atm + (i * step)
        c_oi = random.randint(40000, 150000)
        p_oi = random.randint(40000, 150000)
        c_chg = random.randint(-20000, 50000)
        p_chg = random.randint(-20000, 50000)
        c_ltp = max(5.0, round(200 - (i * 18), 2))
        p_ltp = max(5.0, round(200 + (i * 18), 2))
        
        tot_c_oi += c_oi
        tot_p_oi += p_oi
        tot_c_chg += c_chg
        tot_p_chg += p_chg
        
        diff = p_chg - c_chg
        dom = "🟢 Bulls Active" if diff > 0 else ("🔴 Bears Active" if diff < 0 else "⚪ Neutral")
        
        rows.append({
            'CE Chg OI': c_chg,
            'CE Total OI': c_oi,
            'CE LTP': c_ltp,
            'Strike Price': float(strike),
            'PE LTP': p_ltp,
            'PE Total OI': p_oi,
            'PE Chg OI': p_chg,
            'Net Diff (PE - CE Chg)': diff,
            'Dominance': dom
        })
    return spot_price, atm, pd.DataFrame(rows), tot_c_oi, tot_p_oi, tot_c_chg, tot_p_chg

# ५. मेन एक्झिक्युशन (Live vs Dummy Check)
is_live = False
chain_df = pd.DataFrame()

if api_key and client_id and password and totp_token:
    smart_api, status_msg = get_angel_session(api_key, client_id, password, totp_token)
    if status_msg == "SUCCESS":
        st.sidebar.success("🟢 Angel One Live Connected!")
        is_live = True
    else:
        st.sidebar.error(f"❌ Login Failed: {status_msg}")

if not is_live:
    st.sidebar.info("ℹ️ Running in Demo Mode (Dummy Live Data)")
    underlying_price, atm_strike, df, tot_call_oi, tot_put_oi, tot_ce_chg_oi, tot_pe_chg_oi = generate_dummy_data(symbol)

# ६. डॅशबोर्ड डिस्प्ले
st.metric(label=f"{symbol} चालू किंमत (Spot Price)", value=f"₹{underlying_price:,.2f}")

# अ‍ॅग्रीगेटेड समरी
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

# सिग्नल्स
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

# ऑप्शन्स टेबल (Large Font & ATM Highlighted)
st.markdown("---")
st.subheader("📋 3. स्ट्राइक-वाईज तपशीलवार ऑप्शन्स डेटा (ATM Highlighted)")

def apply_formatting(row):
    is_atm = row['Strike Price'] == atm_strike
    if is_atm:
        return ['background-color: #FFD700; color: #000000; font-weight: bold; font-size: 22px;'] * len(row)
    else:
        styles = ['font-size: 20px;'] * len(row)
        val = row['Net Diff (PE - CE Chg)']
        max_val = df['Net Diff (PE - CE Chg)'].abs().max() if len(df) > 0 else 0
        threshold = max_val * 0.5 if max_val > 0 else 0
        
        if abs(val) >= threshold and val != 0:
            diff_idx = df.columns.get_loc('Net Diff (PE - CE Chg)')
            if val > 0:
                styles[diff_idx] = 'font-size: 20px; font-weight: bold; color: #00FF00; background-color: rgba(0, 255, 0, 0.15);'
            else:
                styles[diff_idx] = 'font-size: 20px; font-weight: bold; color: #FF4D4D; background-color: rgba(255, 0, 0, 0.15);'
        return styles

styled_df = df[['CE Chg OI', 'CE Total OI', 'CE LTP', 'Strike Price', 'PE LTP', 'PE Total OI', 'PE Chg OI', 'Net Diff (PE - CE Chg)', 'Dominance']].style.apply(
    apply_formatting, axis=1
)

st.dataframe(styled_df, use_container_width=True, height=600)

# व्हिज्युअल चार्ट
st.markdown("---")
st.subheader("📈 4. Visual Open Interest Bar Chart")
fig = go.Figure()
fig.add_trace(go.Bar(x=df['Strike Price'], y=df['CE Chg OI'], name='Call Change in OI', marker_color='red'))
fig.add_trace(go.Bar(x=df['Strike Price'], y=df['PE Chg OI'], name='Put Change in OI', marker_color='green'))
fig.update_layout(barmode='group', xaxis_title="Strike Price", yaxis_title="Change in Open Interest", height=400)

st.plotly_chart(fig, use_container_width=True)

if auto_refresh:
    time.sleep(30)
    st.rerun()
