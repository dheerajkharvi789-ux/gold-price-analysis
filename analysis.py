import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.graph_objects as go
import plotly.express as px
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# -----------------------------
# AUTO REFRESH EVERY 30 SECONDS
# -----------------------------
st_autorefresh(interval=30*1000, key="gold_dashboard_refresh")

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Gold Market Pro Dashboard", layout="wide", page_icon="💎")

# -----------------------------
# CUSTOM CSS - NAVY THEME + GOLD HEADINGS
# -----------------------------
st.markdown("""
<style>
body, .block-container, .stApp, .sidebar .sidebar-content {
    background-color: #0A1F44 !important;
    color: #FFFFFF !important;
}
.stSidebar {
    background-color: #081A3B !important;
}
h1, h2, h3, h4, h5, h6 {
    color: #FFD700 !important;
    font-size: 2em !important;
    animation: colorflash 2s infinite;
}
.stMetric {
    background-color: #142850 !important;
    color: #FFFFFF !important;
    padding: 15px;
    border-radius: 12px;
    font-size: 1.3em;
    font-weight: bold;
    text-align: center;
}
.alert { padding:15px; border-radius:12px; margin-bottom:10px; font-weight:bold; text-align:center; font-size:20px; animation: flash 1s infinite; }
.alert-up { background-color:#0f3; color:black; }
.alert-down { background-color:#f33; color:black; }

.price-label { font-size:1.8em; font-weight:bold; animation: colorflash 2s infinite; }

label, .css-1aumxhk { color:#FFD700 !important; font-weight:bold; }

@keyframes flash {
  0% {opacity:1;}
  50% {opacity:0.3;}
  100% {opacity:1;}
}
@keyframes colorflash {
  0% {color:#FFD700;}
  25% {color:#FFFFFF;}
  50% {color:#FFD700;}
  75% {color:#FFFFFF;}
  100% {color:#FFD700;}
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_csv("GoldUSD.csv")
df['Date'] = pd.to_datetime(df['Date'])
df = df.sort_values("Date")

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("💎 Dashboard Filters")
start_date = st.sidebar.date_input("Start Date", df['Date'].min())
end_date = st.sidebar.date_input("End Date", df['Date'].max())
ma_period = st.sidebar.slider("Moving Average Period (days)", min_value=5, max_value=100, value=30, step=1)
alert_threshold = st.sidebar.number_input("Alert Threshold (%)", min_value=0.1, max_value=10.0, value=1.0, step=0.1)

df = df[(df['Date'] >= pd.to_datetime(start_date)) & (df['Date'] <= pd.to_datetime(end_date))]

# -----------------------------
# LIVE GOLD PRICE
# -----------------------------
def get_live_gold_price():
    url = "https://api.gold-api.com/price/XAU"
    try:
        response = requests.get(url)
        data = response.json()
        return data["price"]
    except:
        return df['Close'].iloc[-1]

# -----------------------------
# ALERT FUNCTION
# -----------------------------
def check_alert(live, prev, threshold):
    change_pct = ((live-prev)/prev)*100
    if change_pct >= threshold:
        return f"💹 PRICE UP: +{change_pct:.2f}% 🔺", "alert-up"
    elif change_pct <= -threshold:
        return f"📉 PRICE DOWN: {change_pct:.2f}% 🔻", "alert-down"
    else:
        return None, None

# -----------------------------
# SPARKLINE FUNCTION
# -----------------------------
def plot_sparkline(prices, color="gold"):
    fig = go.Figure(go.Scatter(y=prices, mode='lines', line=dict(color=color)))
    fig.update_layout(
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        margin=dict(l=0,r=0,t=0,b=0),
        height=50,
        paper_bgcolor="#0A1F44",
        plot_bgcolor="#0A1F44"
    )
    return fig

# -----------------------------
# DASHBOARD TITLE
# -----------------------------
st.title("💎 Gold Market Pro Dashboard")
st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", unsafe_allow_html=True)

# -----------------------------
# KPIs
# -----------------------------
live_price = get_live_gold_price()
prev_price = df['Close'].iloc[-1]

col1, col2, col3, col4 = st.columns(4)
last_30 = df['Close'].tail(30)

col1.markdown(f'<div class="price-label">💰 Live Price: {round(live_price,2)} USD</div>', unsafe_allow_html=True)
col1.plotly_chart(plot_sparkline(last_30, color="gold"), use_container_width=True, key="spark1")

col2.markdown(f'<div class="price-label">📈 Highest Price: {round(df["Close"].max(),2)} USD</div>', unsafe_allow_html=True)
col2.plotly_chart(plot_sparkline(df['Close'].tail(30), color="cyan"), use_container_width=True, key="spark2")

col3.markdown(f'<div class="price-label">📉 Lowest Price: {round(df["Close"].min(),2)} USD</div>', unsafe_allow_html=True)
col3.plotly_chart(plot_sparkline(df['Close'].tail(30), color="magenta"), use_container_width=True, key="spark3")

col4.markdown(f'<div class="price-label">📊 Average Price: {round(df["Close"].mean(),2)} USD</div>', unsafe_allow_html=True)
col4.plotly_chart(plot_sparkline(df['Close'].tail(30), color="orange"), use_container_width=True, key="spark4")

# -----------------------------
# LIVE ALERT
# -----------------------------
alert_msg, alert_style = check_alert(live_price, prev_price, threshold=alert_threshold)
if alert_msg:
    st.markdown(f'<div class="alert {alert_style}">{alert_msg}</div>', unsafe_allow_html=True)
    st.audio("https://actions.google.com/sounds/v1/alarms/beep_short.ogg", start_time=0)

# -----------------------------
# CANDLESTICK CHART WITH ARROWS
# -----------------------------
fig_candle = go.Figure(data=[go.Candlestick(
    x=df['Date'], open=df['Open'], high=df['High'], low=df['Low'], close=df['Close']
)])
# Add arrows for last 5 days
for i in range(-5,0):
    if df['Close'].iloc[i] > df['Open'].iloc[i]:
        fig_candle.add_annotation(x=df['Date'].iloc[i], y=df['High'].iloc[i]+5,
                                  text="⬆", showarrow=False, font=dict(size=20,color="lime"))
    else:
        fig_candle.add_annotation(x=df['Date'].iloc[i], y=df['Low'].iloc[i]-5,
                                  text="⬇", showarrow=False, font=dict(size=20,color="red"))

fig_candle.update_layout(
    height=500,
    title=dict(text="Candlestick Chart", font=dict(size=30, color="#FFD700", family="Arial, sans-serif")),
    template="plotly_dark",
    paper_bgcolor="#0A1F44",
    plot_bgcolor="#0A1F44"
)
st.plotly_chart(fig_candle, use_container_width=True, key="candle_unique")

# -----------------------------
# MOVING AVERAGE
# -----------------------------
df['MA'] = df['Close'].rolling(ma_period).mean()
fig_ma = go.Figure()
fig_ma.add_trace(go.Scatter(x=df['Date'], y=df['Close'], name="Close", line=dict(color="gold")))
fig_ma.add_trace(go.Scatter(x=df['Date'], y=df['MA'], name=f"MA{ma_period}", line=dict(color="cyan")))
fig_ma.update_layout(
    title=dict(text=f"Moving Average ({ma_period} days)", font=dict(size=28, color="#FFD700", family="Arial, sans-serif")),
    template="plotly_dark",
    paper_bgcolor="#0A1F44",
    plot_bgcolor="#0A1F44"
)
st.plotly_chart(fig_ma, use_container_width=True, key="ma_unique")

# -----------------------------
# HISTOGRAM & PIVOT TABLES
# -----------------------------
df['Daily Change'] = df['Close'] - df['Open']
fig_vol = px.histogram(df, x='Daily Change', nbins=30, color_discrete_sequence=['orange'])
fig_vol.update_layout(title=dict(text="Daily Volatility", font=dict(size=28, color="#FFD700")),
                      template="plotly_dark", paper_bgcolor="#0A1F44", plot_bgcolor="#0A1F44")
st.plotly_chart(fig_vol, use_container_width=True, key="vol_unique")

df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
year_pivot = df.groupby('Year')['Close'].mean().reset_index()
month_pivot = df.groupby('Month')['Close'].mean().reset_index()

fig_year = px.bar(year_pivot, x='Year', y='Close', color='Close', text='Close', color_continuous_scale='Viridis')
fig_year.update_layout(title=dict(text="Yearly Pivot Table", font=dict(size=28, color="#FFD700")),
                       template="plotly_dark", paper_bgcolor="#0A1F44", plot_bgcolor="#0A1F44")
st.plotly_chart(fig_year, use_container_width=True, key="year_pivot")

fig_month = px.bar(month_pivot, x='Month', y='Close', color='Close', text='Close', color_continuous_scale='Cividis')
fig_month.update_layout(title=dict(text="Monthly Pivot Table", font=dict(size=28, color="#FFD700")),
                        template="plotly_dark", paper_bgcolor="#0A1F44", plot_bgcolor="#0A1F44")
st.plotly_chart(fig_month, use_container_width=True, key="month_pivot")

# -----------------------------
# FORECAST
# -----------------------------
df['Days'] = np.arange(len(df))
X = df[['Days']]
y = df['Close']

lr_model = LinearRegression()
lr_model.fit(X, y)
lr_forecast = lr_model.predict(np.arange(len(df), len(df)+90).reshape(-1,1))

rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
rf_model.fit(X, y)
rf_forecast = rf_model.predict(np.arange(len(df), len(df)+90).reshape(-1,1))

future_dates = pd.date_range(df['Date'].iloc[-1], periods=90)
forecast_df = pd.DataFrame({"Date": future_dates, "LR": lr_forecast, "RF": rf_forecast})

fig_forecast = go.Figure()
fig_forecast.add_trace(go.Scatter(x=df['Date'], y=df['Close'], name="Historical", line=dict(color="gold")))
fig_forecast.add_trace(go.Scatter(x=forecast_df['Date'], y=forecast_df['LR'], name="Linear Regression", line=dict(color="cyan", dash="dash")))
fig_forecast.add_trace(go.Scatter(x=forecast_df['Date'], y=forecast_df['RF'], name="Random Forest", line=dict(color="magenta", dash="dot")))
fig_forecast.update_layout(title=dict(text="🔮 90-Day Forecast", font=dict(size=28, color="#FFD700")),
                           template="plotly_dark", paper_bgcolor="#0A1F44", plot_bgcolor="#0A1F44")
st.plotly_chart(fig_forecast, use_container_width=True, key="forecast_unique")

# -----------------------------
# TECHNICAL INDICATORS: RSI & BOLLINGER
# -----------------------------
delta = df['Close'].diff()
gain = delta.clip(lower=0)
loss = -1*delta.clip(upper=0)
avg_gain = gain.rolling(14).mean()
avg_loss = loss.rolling(14).mean()
rs = avg_gain / avg_loss
df['RSI'] = 100 - (100 / (1 + rs))

df['MA20'] = df['Close'].rolling(20).mean()
df['BB_up'] = df['MA20'] + 2*df['Close'].rolling(20).std()
df['BB_down'] = df['MA20'] - 2*df['Close'].rolling(20).std()

fig_bb = go.Figure()
fig_bb.add_trace(go.Scatter(x=df['Date'], y=df['Close'], name="Close", line=dict(color="gold")))
fig_bb.add_trace(go.Scatter(x=df['Date'], y=df['BB_up'], name="BB Upper", line=dict(color="cyan", dash="dot")))
fig_bb.add_trace(go.Scatter(x=df['Date'], y=df['BB_down'], name="BB Lower", line=dict(color="cyan", dash="dot")))
fig_bb.update_layout(title=dict(text="Bollinger Bands", font=dict(size=28, color="#FFD700")),
                     template="plotly_dark", paper_bgcolor="#0A1F44", plot_bgcolor="#0A1F44")
st.plotly_chart(fig_bb, use_container_width=True, key="bb_unique")

fig_rsi = go.Figure()
fig_rsi.add_trace(go.Scatter(x=df['Date'], y=df['RSI'], line=dict(color="magenta")))
fig_rsi.update_layout(title=dict(text="RSI (Relative Strength Index)", font=dict(size=28, color="#FFD700")),
                      template="plotly_dark", paper_bgcolor="#0A1F44", plot_bgcolor="#0A1F44")
st.plotly_chart(fig_rsi, use_container_width=True, key="rsi_unique")

# -----------------------------
# LATEST DATA TABLE
# -----------------------------
st.subheader("📊 Latest Data")
st.dataframe(df.tail(10))