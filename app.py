import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import time

# १. पेज कॉन्फिगरेशन
st.set_page_config(
    page_title="Upstox Live Option Chain Terminal",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Upstox Option Chain Terminal & Signal Engine")

# सेशन स्टेट - मागील OI स्टोअर करण्यासाठी (Chg OI कॅल्क्युलेट करण्यासाठी)
if 'prev_oi_data' not in st.session_state:
    st.session_state['prev_oi_data'] = {}

# २. Upstox Option Chain Fetcher Engine
def fetch_upstox_option_chain(access_token, symbol):
    instrument_key = "NSE_INDEX|Nifty 50" if symbol == "NIFTY" else "NSE_INDEX|Nifty Bank"
    url = f"https://api.upstox.com/v2/option/chain?instrument_key={requests.utils.quote(instrument_key)}&expiry_date=current_week"
    
    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {access_token.strip()}'
    }
    
    try:
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            json_res = res.json()
            if 'data' in json_res and len(json_res['data']) > 0:
                return json_res['data'], "SUCCESS"
        return None, f"HTTP Error {res.status_code}"
    except Exception as e:
        return None, str(e)

# ३. साईडबार
st.sidebar.header("⚙️ डॅशबोर्ड सेटिंग्ज")
symbol = st.sidebar.selectbox("इंडेक्स निवडा:", ["NIFTY", "BANKNIFTY"])

secrets_token = ""
if "upstox" in st.secrets and "access_token" in st.secrets["upstox"]:
    secrets_token = st.secrets["upstox"]["access_token"]

token_input = st.sidebar.text_input("Upstox Access Token:", value=secrets_token, type="password")
auto_refresh = st.sidebar.checkbox("ऑटो-रिफ्रेश (प्रत्येक ६० सेकंद)", value=True)

if st.sidebar.button("🔄 Force Refresh"):
    st.rerun()

chain_data = []
tot_call_oi, tot_put_oi = 0, 0
tot_ce_chg_oi, tot_pe_chg_oi = 0, 0
underlying_price = 0
is_live = False

if token_input.strip():
    raw_data, status_msg = fetch_upstox_option_chain(token_input, symbol)
    if status_msg == "SUCCESS" and raw_data:
        is_live = True
        st.sidebar.success("🟢 Upstox Live Feed Active!")
        
        underlying_price = raw_data[0].get('underlying_spot_price', 0) if raw_data else 0
        step = 50 if symbol == "NIFTY" else 100
        
        if underlying_price > 0:
            atm_strike = round(underlying_price / step) * step
            min_strike = atm_strike - (10 * step)
            max_strike = atm_strike + (10 * step)
        else:
            atm_strike = 0
            min_strike, max_strike = 0, 999999

        current_oi_state = {}

        for item in raw_data:
            strike = item.get('strike_price', 0)
            
            if min_strike <= strike <= max_strike:
                call_opt = item.get('call_options', {})
                put_opt = item.get('put_options', {})
                
                ce_mkt = call_opt.get('market_data', {}) if isinstance(call_opt, dict) else {}
                pe_mkt = put_opt.get('market_data', {}) if isinstance(put_opt, dict) else {}
                
                # Total OI
                ce_oi = ce_mkt.get('oi') if ce_mkt.get('oi') is not None else call_opt.get('oi', 0)
                pe_oi = pe_mkt.get('oi') if pe_mkt.get('oi') is not None else put_opt.get('oi', 0)
                
                # LTP
                ce_ltp = ce_mkt.get('ltp') if ce_mkt.get('ltp') is not None else call_opt.get('ltp', 0.0)
                pe_ltp = pe_mkt.get('ltp') if pe_mkt.get('ltp') is not None else put_opt.get('ltp', 0.0)

                # Upstox API कडून जर oi_day_change आला तर तो घ्या, नसेल तर २ तंत्राने Auto-Calculate करा
                ce_chg_raw = ce_mkt.get('oi_day_change') or ce_mkt.get('net_change') or 0
                pe_chg_raw = pe_mkt.get('oi_day_change') or pe_mkt.get('net_change') or 0

                # Auto-Calculation Logic (इथे मागील Total OI सोबत तुलना करून Chg OI काढला जातो)
                prev_ce_oi = st.session_state['prev_oi_data'].get(f"{symbol}_{strike}_CE", ce_oi)
                prev_pe_oi = st.session_state['prev_oi_data'].get(f"{symbol}_{strike}_PE", pe_oi)

                ce_chg = ce_chg_raw if ce_chg_raw != 0 else (ce_oi - prev_ce_oi)
                pe_chg = pe_chg_raw if pe_chg_raw != 0 else (pe_oi - prev_pe_oi)

                # सध्याचा OI सेव्ह करणे
                current_oi_state[f"{symbol}_{strike}_CE"] = ce_oi
                current_oi_state[f"{symbol}_{strike}_PE"] = pe_oi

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

        st.session_state['prev_oi_data'].update(current_oi_state)
    else:
        st.sidebar.error(f"❌ Token Failure: {status_msg}")

if is_live and len(chain_data) > 0:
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

    # ५. सिग्नल्स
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

    # ६. कस्टम डायरेक्ट HTML रेंडरिंग टेबल ( Guaranteed High Font Size & Bold ATM )
    st.markdown("---")
    st.subheader("📋 3. स्ट्राइक-वाईज तपशीलवार ऑप्शन्स डेटा (ATM Highlighted)")

    cols = ['CE Chg OI', 'CE Total OI', 'CE LTP', 'Strike Price', 'PE LTP', 'PE Total OI', 'PE Chg OI', 'Net Diff (PE - CE Chg)', 'Dominance']

    table_html = """
    <style>
    .custom-table {
        width: 100%;
        border-collapse: collapse;
        font-family: Arial, sans-serif;
        margin-top: 10px;
    }
    .custom-table th {
        background-color: #1e222d;
        color: #ffffff;
        font-size: 22px !important;
        font-weight: bold;
        padding: 14px 10px;
        border: 1px solid #363c4e;
        text-align: center;
    }
    .custom-table td {
        font-size: 22px !important;
        font-weight: bold;
        padding: 12px 10px;
        border: 1px solid #2a2e3d;
        text-align: center;
        color: #e0e0e0;
    }
    .atm-row td {
        background-color: #FFD700 !important;
        color: #000000 !important;
        font-size: 26px !important;
        font-weight: 900 !important;
    }
    .bull-diff {
        color: #00FF00 !important;
        background-color: rgba(0, 255, 0, 0.15);
    }
    .bear-diff {
        color: #FF4D4D !important;
        background-color: rgba(255, 0, 0, 0.15);
    }
    </style>
    <table class="custom-table">
    <thead>
    <tr>
    """

    for c in cols:
        table_html += f"<th>{c}</th>"
    table_html += "</tr></thead><tbody>"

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
                if val > 0:
                    cell_style = ' class="bull-diff"'
                else:
                    cell_style = ' class="bear-diff"'
                    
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

    # ७. व्हिज्युअल चार्ट
    st.markdown("---")
    st.subheader("📈 4. Visual Open Interest Bar Chart")
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df['Strike Price'], y=df['CE Chg OI'], name='Call Change in OI', marker_color='red'))
    fig.add_trace(go.Bar(x=df['Strike Price'], y=df['PE Chg OI'], name='Put Change in OI', marker_color='green'))
    fig.update_layout(barmode='group', xaxis_title="Strike Price", yaxis_title="Change in Open Interest", height=450)

    st.plotly_chart(fig, use_container_width=True)

if auto_refresh:
    time.sleep(30)
    st.rerun()
