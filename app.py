import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import time
import random

# १. स्ट्रीमलिट पेज कॉन्फिगरेशन
st.set_page_config(
    page_title="NSE Live Option Chain Terminal",
    page_icon="📈",
    layout="wide"
)

st.title("📈 NSE Live Option Chain Terminal & Signal Engine")

# २. Upstox Option Chain Fetcher
def fetch_upstox_option_chain(access_token, symbol):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {access_token.strip()}'
    }
    
    try:
        # Step A: Expiry Date मिळवणे
        exp_url = f"https://api.upstox.com/v2/option/contract?instrument_key={instrument_key}"
        exp_res = requests.get(exp_url, headers=headers, timeout=5)
        
        expiry_date = None
        if exp_res.status_code == 200:
            exp_data = exp_res.json().get('data', [])
            if exp_data:
                expiry_date = exp_data[0].get('expiry')
        
        # Step B: Option Chain मागवणे
        chain_url = "https://api.upstox.com/v2/option/chain"
        params = {'instrument_key': instrument_key}
        if expiry_date:
            params['expiry_date'] = expiry_date

        res = requests.get(chain_url, headers=headers, params=params, timeout=8)
        if res.status_code == 200:
            data = res.json().get('data', [])
            return data, "SUCCESS"
        else:
            return None, f"HTTP {res.status_code}"
    except Exception as e:
        return None, str(e)

# ३. फॉलबॅक डेटा जर API कडून डेटा आला नाही तर
def generate_fallback_data(symbol):
    spot_price = 24500.0 if symbol == "NIFTY" else 52500.0
    step = 50 if symbol == "NIFTY" else 100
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

# ४. साईडबार
st.sidebar.header("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])

secrets_token = ""
if "upstox" in st.secrets and "access_token" in st.secrets["upstox"]:
    secrets_token = st.secrets["upstox"]["access_token"]

token_input = st.sidebar.text_input("Upstox Access Token:", value=secrets_token, type="password")
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (प्रत्येक ६० सेकंद)", value=False)

chain_data = []
tot_call_oi, tot_put_oi = 0, 0
tot_ce_chg_oi, tot_pe_chg_oi = 0, 0
underlying_price = 0
is_live = False

if token_input.strip():
    raw_data, status_msg = fetch_upstox_option_chain(token_input, symbol)
    if status_msg == "SUCCESS" and raw_data:
        # १. स्पॉट प्राईस अचूकपणे शोधणे (Upstox multiple key checks)
        for item in raw_data:
            sp = item.get('underlying_spot_price') or item.get('underlying_price') or item.get('spot_price')
            if sp and float(sp) > 0:
                underlying_price = float(sp)
                break
        
        step = 50 if symbol == "NIFTY" else 100
        
        if underlying_price > 0:
            atm_strike = round(underlying_price / step) * step
            min_strike = atm_strike - (10 * step)
            max_strike = atm_strike + (10 * step)
        else:
            min_strike, max_strike = 0, 999999

        for item in raw_data:
            strike = item.get('strike_price', 0)
            
            # ATM ±10 स्ट्राइक्स फिल्टर
            if min_strike <= strike <= max_strike:
                call_opt = item.get('call_options', {})
                put_opt = item.get('put_options', {})
                
                ce_mkt = call_opt.get('market_data', {}) if isinstance(call_opt, dict) else {}
                pe_mkt = put_opt.get('market_data', {}) if isinstance(put_opt, dict) else {}
                
                ce_oi = ce_mkt.get('oi') if ce_mkt.get('oi') is not None else call_opt.get('oi', 0)
                pe_oi = pe_mkt.get('oi') if pe_mkt.get('oi') is not None else put_opt.get('oi', 0)
                
                ce_chg = ce_mkt.get('oi_day_change') if ce_mkt.get('oi_day_change') is not None else call_opt.get('oi_day_change', 0)
                pe_chg = pe_mkt.get('oi_day_change') if pe_mkt.get('oi_day_change') is not None else put_opt.get('oi_day_change', 0)
                
                ce_ltp = ce_mkt.get('ltp') if ce_mkt.get('ltp') is not None else call_opt.get('ltp', 0)
                pe_ltp = pe_mkt.get('ltp') if pe_mkt.get('ltp') is not None else put_opt.get('ltp', 0)
                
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
        
        # OI Data Validation
        if len(chain_data) > 0 and (tot_call_oi > 0 or tot_put_oi > 0):
            is_live = True
            st.sidebar.success("🟢 Upstox Live Feed Connected!")
        else:
            st.sidebar.warning("⚠️ Upstox API Active (Market closed or zero OI received)")

if not is_live:
    st.sidebar.info("ℹ️ Running Simulated Live Terminal Data")
    underlying_price, records = generate_fallback_data(symbol)
    chain_data = []
    tot_call_oi, tot_put_oi, tot_ce_chg_oi, tot_pe_chg_oi = 0, 0, 0, 0
    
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
            'CE Chg OI': ce_chg, 
            'CE Total OI': ce_oi, 
            'CE LTP': ce['lastPrice'],
            'Strike Price': strike,
            'PE LTP': pe['lastPrice'], 
            'PE Total OI': pe_oi, 
            'PE Chg OI': pe_chg,
            'Net Diff (PE - CE Chg)': diff, 
            'Dominance': dom
        })

df = pd.DataFrame(chain_data)
df = df.sort_values('Strike Price').reset_index(drop=True)

st.metric(label=f"{symbol} चालू किंमत (Spot Price)", value=f"₹{underlying_price:,.2f}")

# ५. अ‍ॅग्रीगेटेड समरी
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

# ६. सिग्नल्स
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

# ७. टेबल स्टायलिंग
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

# ८. चार्ट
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
