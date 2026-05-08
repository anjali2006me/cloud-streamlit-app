import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 20px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    }
    .metric-value { font-size: 2rem; font-weight: 700; }
    .metric-label { font-size: 0.9rem; opacity: 0.85; margin-top: 4px; }
    .stSelectbox > div { border-radius: 8px; }
    h1 { color: #2d3748; }
</style>
""", unsafe_allow_html=True)

# ── Synthetic data ─────────────────────────────────────────────────────────────
@st.cache_data
def generate_data():
    np.random.seed(42)
    n = 500
    regions     = ["North", "South", "East", "West"]
    categories  = ["Electronics", "Clothing", "Food", "Home", "Sports"]
    start       = datetime(2023, 1, 1)

    df = pd.DataFrame({
        "date":     [start + timedelta(days=int(x)) for x in np.random.randint(0, 365, n)],
        "region":   np.random.choice(regions, n),
        "category": np.random.choice(categories, n),
        "sales":    np.random.normal(5000, 1500, n).clip(500).round(2),
        "units":    np.random.randint(1, 50, n),
        "profit":   np.random.normal(1200, 400, n).clip(100).round(2),
        "customer_rating": np.random.uniform(3.0, 5.0, n).round(1),
    })
    df["month"] = df["date"].dt.strftime("%b %Y")
    df["quarter"] = "Q" + df["date"].dt.quarter.astype(str)
    return df

df = generate_data()

# ── Sidebar filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/combo-chart.png", width=60)
    st.title("Filters")

    selected_regions = st.multiselect(
        "Region", options=df["region"].unique(), default=df["region"].unique()
    )
    selected_cats = st.multiselect(
        "Category", options=df["category"].unique(), default=df["category"].unique()
    )
    quarter_filter = st.selectbox("Quarter", ["All"] + sorted(df["quarter"].unique().tolist()))
    st.divider()
    st.caption("📊 Sales Analytics Dashboard v1.0")

# ── Apply filters ──────────────────────────────────────────────────────────────
filtered = df[df["region"].isin(selected_regions) & df["category"].isin(selected_cats)]
if quarter_filter != "All":
    filtered = filtered[filtered["quarter"] == quarter_filter]

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("📊 Sales Analytics Dashboard")
st.caption(f"Showing **{len(filtered):,}** transactions · Data period: Jan – Dec 2023")
st.divider()

# ── KPI cards ──────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
total_sales  = filtered["sales"].sum()
total_profit = filtered["profit"].sum()
avg_rating   = filtered["customer_rating"].mean()
total_units  = filtered["units"].sum()

for col, label, value, fmt in [
    (k1, "Total Sales",    total_sales,  "${:,.0f}"),
    (k2, "Total Profit",   total_profit, "${:,.0f}"),
    (k3, "Avg Rating",     avg_rating,   "{:.2f} ⭐"),
    (k4, "Units Sold",     total_units,  "{:,}"),
]:
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{fmt.format(value)}</div>
        <div class="metric-label">{label}</div>
    </div>""", unsafe_allow_html=True)

st.write("")

# ── Row 1: Line chart + Pie chart ─────────────────────────────────────────────
c1, c2 = st.columns([2, 1])

with c1:
    st.subheader("📈 Monthly Sales Trend")
    monthly = (
        filtered.groupby(filtered["date"].dt.to_period("M"))["sales"]
        .sum().reset_index()
    )
    monthly["date"] = monthly["date"].astype(str)
    fig_line = px.line(
        monthly, x="date", y="sales",
        markers=True, color_discrete_sequence=["#667eea"],
        labels={"date": "Month", "sales": "Sales ($)"},
    )
    fig_line.update_layout(margin=dict(t=10, b=10), hovermode="x unified")
    st.plotly_chart(fig_line, use_container_width=True)

with c2:
    st.subheader("🗂️ Sales by Category")
    cat_sales = filtered.groupby("category")["sales"].sum().reset_index()
    fig_pie = px.pie(
        cat_sales, names="category", values="sales",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        hole=0.4,
    )
    fig_pie.update_layout(margin=dict(t=10, b=10), showlegend=True)
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Row 2: Bar chart + Scatter ─────────────────────────────────────────────────
c3, c4 = st.columns(2)

with c3:
    st.subheader("🌍 Sales by Region")
    region_sales = filtered.groupby("region")["sales"].sum().reset_index().sort_values("sales", ascending=True)
    fig_bar = px.bar(
        region_sales, x="sales", y="region", orientation="h",
        color="sales", color_continuous_scale="Purples",
        labels={"sales": "Total Sales ($)", "region": ""},
    )
    fig_bar.update_layout(margin=dict(t=10, b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_bar, use_container_width=True)

with c4:
    st.subheader("💰 Profit vs Sales")
    fig_scatter = px.scatter(
        filtered, x="sales", y="profit",
        color="category", size="units",
        opacity=0.65,
        color_discrete_sequence=px.colors.qualitative.Vivid,
        labels={"sales": "Sales ($)", "profit": "Profit ($)"},
    )
    fig_scatter.update_layout(margin=dict(t=10, b=10))
    st.plotly_chart(fig_scatter, use_container_width=True)

# ── Row 3: Heatmap ─────────────────────────────────────────────────────────────
st.subheader("🗓️ Sales Heatmap — Region × Quarter")
heat_data = filtered.pivot_table(index="region", columns="quarter", values="sales", aggfunc="sum").fillna(0)
fig_heat = px.imshow(
    heat_data, text_auto=".2s", aspect="auto",
    color_continuous_scale="Blues",
    labels={"color": "Sales ($)"},
)
fig_heat.update_layout(margin=dict(t=10, b=10))
st.plotly_chart(fig_heat, use_container_width=True)

# ── Raw data expander ──────────────────────────────────────────────────────────
with st.expander("🔍 View Raw Data"):
    st.dataframe(
        filtered.sort_values("date", ascending=False).reset_index(drop=True),
        use_container_width=True, height=300,
    )
    csv = filtered.to_csv(index=False).encode()
    st.download_button("⬇️ Download CSV", csv, "sales_data.csv", "text/csv")
