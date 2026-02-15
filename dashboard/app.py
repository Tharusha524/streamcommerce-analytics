"""
StreamCommerce Analytics — Interactive Dashboard
==================================================
A Streamlit-based business intelligence dashboard.

Launch:
    streamlit run dashboard/app.py
"""

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import json
import logging
import psycopg2
from datetime import datetime, timedelta

# ── Page Config ──────────────────────────────────────────────

st.set_page_config(
    page_title="StreamCommerce Analytics",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────

st.markdown("""
<style>
/* --- Deep Space Glassmorphism Theme --- */
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

.stApp {
    background: radial-gradient(circle at top right, #0a0a1a, #000000);
}

/* Glass Cards */
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 24px !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.8);
    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(102, 126, 234, 0.4);
    transform: translateY(-5px);
}

[data-testid="stMetricLabel"] { 
    color: #a0a0c0; 
    font-size: 0.9rem !important;
    font-weight: 400 !important;
    letter-spacing: 0.5px;
}

[data-testid="stMetricValue"] { 
    color: #ffffff; 
    font-weight: 700 !important;
    font-size: 2rem !important;
    text-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
}

/* Custom Header Styling */
h1 { 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text; 
    -webkit-text-fill-color: transparent;
    font-weight: 700 !important;
    font-size: 3rem !important;
}

h2, h3 {
    color: #e0e0f0 !important;
    font-weight: 600 !important;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background: rgba(10, 10, 20, 0.95);
}

/* Tab Styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 24px;
    background: transparent;
}

.stTabs [data-baseweb="tab"] {
    height: 50px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.05);
    padding: 0 20px;
    color: #a0a0c0;
    transition: all 0.3s ease;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.2)) !important;
    border: 1px solid rgba(102, 126, 234, 0.4) !important;
    color: #ffffff !important;
}

/* Custom KPI Card HTML Helper */
.kpi-container {
    display: flex;
    justify-content: space-between;
}

.kpi-card {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 16px;
    padding: 20px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ── DB Helper ────────────────────────────────────────────────

# Constants and Config
DB_USER = os.getenv("POSTGRES_USER", "dataengineer")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "secure_password_123")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "ecommerce_analytics")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

@st.cache_resource(ttl=300) # Reduced TTL for faster recovery
def get_db_connection():
    """Create a database connection for Streamlit"""
    try:
        conn = psycopg2.connect(
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            connect_timeout=5
        )
        return conn
    except Exception as e:
        return None

def query(sql):
    """Run a SQL query and return a DataFrame with automatic reconnect."""
    try:
        conn = get_db_connection()
        if conn:
            try:
                # Test connection health
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                return pd.read_sql_query(sql, conn)
            except (psycopg2.OperationalError, psycopg2.InterfaceError):
                # Connection was lost, clear cache and retry once
                st.cache_resource.clear()
                conn = get_db_connection()
                return pd.read_sql_query(sql, conn)
        else:
            return pd.DataFrame()
    except Exception as e:
        st.warning(f"Query error: {e}")
        return pd.DataFrame()


# ── Sidebar ──────────────────────────────────────────────────

st.sidebar.image("https://img.icons8.com/nolan/96/analytics.png", width=80)
st.sidebar.title("StreamCommerce")
st.sidebar.caption("Quantum Analytics Engine v2.0")
st.sidebar.markdown("---")

if st.sidebar.button("🔄 Refresh Pipeline"):
    st.cache_resource.clear()
    st.rerun()

st.sidebar.markdown("### 🛠️ System Health")
col1, col2 = st.sidebar.columns(2)
col1.metric("CPU", "12%", "Normal")
col2.metric("RAM", "0.8GB", "Healthy")

st.sidebar.markdown("---")
st.sidebar.markdown("**Data Consistency**")
try:
    txn_total = query("SELECT COUNT(*) as c FROM raw.transactions")["c"].iloc[0]
    st.sidebar.metric("Processed Rows", f"{txn_total:,}")
except Exception:
    st.sidebar.info("Initializing...")

st.sidebar.markdown("---")
if st.sidebar.checkbox("Auto-refresh (Live Mode)"):
    import time
    time.sleep(10)
    st.rerun()

# ── Header ───────────────────────────────────────────────────

st.title("🚀 StreamCommerce Analytics Dashboard")
st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
st.markdown("---")

# ── Tabs ─────────────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview", "💰 Sales", "👥 Customers", "📦 Products", "🚨 Fraud"
])

# ================================================================
# TAB 1: OVERVIEW
# ================================================================
with tab1:
    st.header("✨ Project Intelligence")

    # Predicted Revenue KPI
    forecast = query("SELECT * FROM ml.demand_forecast ORDER BY forecast_date DESC LIMIT 1")
    
    c1, c2, c3, c4 = st.columns(4)

    total = query("SELECT COUNT(*) as v FROM raw.transactions")
    c1.metric("Lifetime Sales", f"{total['v'].iloc[0]:,}" if not total.empty else "0")

    rev = query("SELECT COALESCE(SUM(total_amount),0) as v FROM raw.transactions")
    c2.metric("Total Revenue", f"${rev['v'].iloc[0]:,.2f}" if not rev.empty else "$0")

    if not forecast.empty:
        f_val = forecast['predicted_revenue'].iloc[0]
        f_conf = forecast['confidence_score'].iloc[0] * 100
        c3.metric("Predicted (Tomorrow)", f"${f_val:,.2f}", f"{f_conf:.0f}% confidence", delta_color="normal")
    else:
        c3.metric("Predicted (Tomorrow)", "TBD", "Need 3 days data")

    aov = query("SELECT COALESCE(AVG(total_amount),0) as v FROM raw.transactions")
    c4.metric("Avg Order Value", f"${aov['v'].iloc[0]:,.2f}" if not aov.empty else "$0")

    st.markdown("---")

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("📊 Real-Time Transaction Activity")
        rt = query("""
            SELECT metric_timestamp, transactions_count, revenue, avg_order_value
            FROM analytics.realtime_metrics ORDER BY metric_timestamp DESC LIMIT 60
        """)
        if not rt.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=rt["metric_timestamp"], y=rt["transactions_count"],
                name="Transactions", mode="lines+markers",
                line=dict(color="#667eea", width=3, shape='spline'),
                fill='tozeroy',
                fillcolor='rgba(102, 126, 234, 0.1)'
            ))
            fig.update_layout(
                height=380, template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(showgrid=False), yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                margin=dict(l=0, r=0, t=10, b=0),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("⏳ Waiting for stream processing cycle...")

    with col_right:
        st.subheader("🛰️ Live Event Ticker")
        latest = query("""
            SELECT created_at, product_name, total_amount, country
            FROM raw.transactions ORDER BY created_at DESC LIMIT 8
        """)
        if not latest.empty:
            for _, row in latest.iterrows():
                val = row['created_at']
                if isinstance(val, str):
                    ts = datetime.fromisoformat(val).strftime("%H:%M:%S")
                else:
                    ts = val.strftime("%H:%M:%S")
                st.markdown(f"""
                <div style="padding: 10px; border-bottom: 1px solid rgba(255,255,255,0.05);">
                    <span style="color:#667eea; font-weight:600;">{ts}</span> | 
                    <span style="color:#fff;">{row['product_name']}</span> | 
                    <span style="color:#22c55e;">${row['total_amount']:.2f}</span>
                    <br><small style="color:#a0a0c0;">📍 {row['country']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.caption("No events yet")

# ================================================================
# TAB 2: SALES & FORECASTING
# ================================================================
with tab2:
    st.header("💰 Sales & Prediction")

    col_a, col_b = st.columns([2, 1])

    with col_a:
        st.subheader("Historical vs Predicted Revenue")
        daily = query("""
            SELECT date, total_revenue 
            FROM analytics.daily_sales ORDER BY date
        """)
        
        if not daily.empty and not forecast.empty:
            # Combine history and prediction for a single chart
            hist_trace = go.Scatter(x=daily['summary_date'], y=daily['total_revenue'], 
                                   name="Actual Revenue", line=dict(color="#667eea", width=4))
            
            f_date = forecast['forecast_date'].iloc[0]
            f_val = forecast['predicted_revenue'].iloc[0]
            f_upper = forecast['upper_bound'].iloc[0]
            f_lower = forecast['lower_bound'].iloc[0]
            
            # Prediction point
            pred_trace = go.Scatter(x=[daily['summary_date'].iloc[-1], f_date], 
                                   y=[daily['total_revenue'].iloc[-1], f_val],
                                   name="ML Forecast", line=dict(color="#f97316", width=4, dash='dash'))
            
            # Confidence interval
            bound_trace = go.Scatter(x=[f_date, f_date], y=[f_lower, f_upper],
                                    mode='lines', line=dict(width=0), 
                                    showlegend=False, name='Confidence Interval')

            fig = go.Figure([hist_trace, pred_trace])
            fig.update_layout(height=450, template="plotly_dark",
                            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Gathering historical data for ML model...")

    with col_b:
        st.subheader("Conversion Funnel")
        funnel = query("SELECT * FROM analytics.funnel_metrics ORDER BY metric_date DESC LIMIT 1")
        if not funnel.empty:
            f_data = funnel.iloc[0]
            fig = go.Figure(go.Funnel(
                y = ["Views", "Added to Cart", "Transactions"],
                x = [f_data['views'], f_data['adds_to_cart'], f_data['checkouts']],
                textinfo = "value+percent initial",
                marker = {"color": ["#667eea", "#764ba2", "#22c55e"]}
            ))
            fig.update_layout(height=400, template="plotly_dark",
                            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                            margin=dict(l=0, r=0, t=20, b=0))
            st.plotly_chart(fig, use_container_width=True)
            st.success(f"**Current Conversion Rate: {f_data['conversion_rate']}%**")
        else:
            st.caption("Run batch jobs to view funnel analytics")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("By Category")
        cat = query("SELECT category, SUM(total_amount) as rev FROM raw.transactions GROUP BY category ORDER BY rev DESC")
        if not cat.empty:
            fig = px.bar(cat, x="category", y="rev", color="category",
                         template="plotly_dark", color_discrete_sequence=px.colors.qualitative.Pastel)
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Payment Methods")
        pay = query("SELECT payment_method, transaction_count, total_revenue FROM analytics.payment_analytics ORDER BY total_revenue DESC")
        if not pay.empty:
            fig = px.pie(pay, values="total_revenue", names="payment_method",
                         template="plotly_dark", hole=0.35)
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)

    # Geographic table
    st.subheader("🌍 Sales by Location")
    geo_table = query("SELECT * FROM analytics.geographic_sales ORDER BY total_revenue DESC")
    if not geo_table.empty:
        st.dataframe(geo_table, use_container_width=True, hide_index=True)

# ================================================================
# TAB 3: CUSTOMERS
# ================================================================
with tab3:
    st.header("👥 Customer Analytics")

    segs = query("""
        SELECT segment, COUNT(*) as count, SUM(total_spent) as revenue,
               AVG(avg_order_value) as avg_order
        FROM analytics.customer_segments GROUP BY segment
    """)

    if not segs.empty:
        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(segs, x="segment", y="count", color="segment",
                         template="plotly_dark", title="Customers per Segment",
                         color_discrete_sequence=px.colors.qualitative.Vivid)
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            fig = px.pie(segs, values="revenue", names="segment",
                         template="plotly_dark", title="Revenue per Segment",
                         hole=0.45,
                         color_discrete_sequence=px.colors.qualitative.Vivid)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(segs, use_container_width=True, hide_index=True)
    else:
        st.info("⏳ Run the batch processor first!")

    st.subheader("Top 15 Customers")
    top = query("SELECT * FROM analytics.customer_segments ORDER BY total_spent DESC LIMIT 15")
    if not top.empty:
        st.dataframe(top, use_container_width=True, hide_index=True)

# ================================================================
# TAB 4: PRODUCTS
# ================================================================
with tab4:
    st.header("📦 Product Performance")

    prods = query("SELECT * FROM analytics.product_performance ORDER BY total_sales DESC")
    if not prods.empty:
        fig = px.bar(prods, x="product_name", y="total_sales", color="category",
                     template="plotly_dark", title="Revenue by Product",
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=450, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            fig = px.scatter(prods, x="total_quantity", y="total_sales",
                             color="category", size="transaction_count",
                             template="plotly_dark", title="Quantity vs Revenue",
                             hover_name="product_name")
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            fig = px.bar(prods, x="product_name", y="avg_price", color="category",
                         template="plotly_dark", title="Average Price",
                         color_discrete_sequence=px.colors.qualitative.Pastel)
            fig.update_layout(height=400, showlegend=False, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(prods, use_container_width=True, hide_index=True)
    else:
        st.info("⏳ Run the batch processor first!")

# ================================================================
# TAB 5: FRAUD & ANOMALIES
# ================================================================
with tab5:
    st.header("🛡️ Security Intelligence")

    alerts = query("SELECT * FROM raw.fraud_alerts ORDER BY created_at DESC LIMIT 100")
    
    if not alerts.empty:
        # Robustness: Ensure required columns exist to prevent KeyError
        for col_name in ["severity", "risk_score", "rule", "created_at"]:
            if col_name not in alerts.columns:
                if col_name == "severity": alerts["severity"] = "HIGH"
                if col_name == "risk_score": alerts["risk_score"] = 0.0
                if col_name == "rule": alerts["rule"] = "Unknown"
                if col_name == "created_at": alerts["created_at"] = datetime.now()

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Threats", f"{len(alerts)}")
        
        critical = len(alerts[alerts["severity"] == "CRITICAL"])
        c2.metric("Critical Anomalies", f"{critical}", delta="Review Immediately" if critical > 0 else "Secure")
        
        avg_risk = alerts["risk_score"].mean()
        c3.metric("System Risk Index", f"{avg_risk:.1f}/100")

        st.markdown("---")

        col_table, col_chart = st.columns([2, 1])

        with col_chart:
            st.subheader("Distribution by Rule")
            rule_counts = alerts["rule"].value_counts().reset_index()
            rule_counts.columns = ["rule", "count"]
            fig = px.pie(rule_counts, values="count", names="rule",
                         hole=0.5, template="plotly_dark",
                         color_discrete_sequence=px.colors.qualitative.Bold)
            fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=0, b=0), height=300)
            st.plotly_chart(fig, use_container_width=True)

        with col_table:
            st.subheader("Critical Incident Log")
            # Apply styling to dataframe
            def color_severity(val):
                color = '#ef4444' if val == 'CRITICAL' else '#f97316' if val == 'HIGH' else '#eab308'
                return f'color: {color}; font-weight: bold'

            styled_df = alerts[['severity', 'rule', 'risk_score', 'created_at']].head(15)
            st.dataframe(styled_df.style.map(color_severity, subset=['severity']), 
                         use_container_width=True, hide_index=True)
    else:
        st.success("✅ No suspicious activity detected in the last window.")
        st.info("The engine is monitoring for: High Amounts, Rapid Purchases, Multi-Country logins, and Statistical Anomalies.")

# ── Footer ───────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "**StreamCommerce Analytics Engine** &nbsp;|&nbsp; "
    "Built with Python · SQLite · Streamlit · Plotly &nbsp;|&nbsp; "
    f"© {datetime.now().year}"
)
