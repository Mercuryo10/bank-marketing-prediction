"""Page 1: Interactive Data Analysis — explore bank marketing data."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from app.utils.data_loader import (
    CATEGORICAL_COLS,
    NUMERICAL_COLS,
    TARGET_COL,
    get_column_info,
    get_numerical_stats,
    load_train_data,
)

# ── Page config ────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="数据分析 — Bank Marketing",
    page_icon="📊",
    layout="wide",
)

st.title("📊 数据分析")
st.caption("交互式探索银行电话营销数据")

# ── Load data (cached) ────────────────────────────────────────────────────────


@st.cache_data
def get_data():
    return load_train_data()


df = get_data()

# ── Sidebar filters ────────────────────────────────────────────────────────────

st.sidebar.header("🔍 筛选条件")

# Month filter
months = ["全部"] + sorted(df["month"].unique().tolist())
selected_month = st.sidebar.selectbox("月份", months)

# Day of week filter
days = ["全部"] + sorted(df["day_of_week"].unique().tolist())
selected_day = st.sidebar.selectbox("星期", days)

# Apply filters
filtered_df = df.copy()
if selected_month != "全部":
    filtered_df = filtered_df[filtered_df["month"] == selected_month]
if selected_day != "全部":
    filtered_df = filtered_df[filtered_df["day_of_week"] == selected_day]

# ── Tabs ───────────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📋 数据总览", "📈 数值分布", "📊 分类对比", "🔬 散点图", "🌡️ 相关性"]
)

# ── Tab 1: Data Overview ──────────────────────────────────────────────────────

with tab1:
    st.subheader("数据总览")

    # Key metrics
    total = len(filtered_df)
    yes_count = (filtered_df[TARGET_COL] == "yes").sum()
    yes_rate = yes_count / total * 100 if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("总记录数", f"{total:,}")
    col2.metric("特征数", f"{len(df.columns) - 1}")
    col3.metric("认购数 (yes)", f"{yes_count:,}")
    col4.metric("认购率", f"{yes_rate:.1f}%")

    st.markdown("---")

    # Column info table
    st.subheader("字段信息")
    st.caption("以下为数据集中所有字段的类型、唯一值数和示例值。")
    col_info = get_column_info(filtered_df)
    st.dataframe(
        pd.DataFrame(col_info),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")

    # Raw data table
    st.subheader("原始数据")
    st.caption("可排序、可搜索的数据表格。")
    show_cols = st.multiselect(
        "选择显示的列",
        options=list(df.columns),
        default=list(df.columns)[:8],
        key="raw_cols",
    )
    if show_cols:
        st.dataframe(
            filtered_df[show_cols],
            use_container_width=True,
            hide_index=True,
        )

# ── Tab 2: Numerical Distributions ────────────────────────────────────────────

with tab2:
    st.subheader("数值特征分布")

    num_feature = st.selectbox(
        "选择一个数值特征",
        NUMERICAL_COLS,
        key="num_dist_select",
    )

    col_a, col_b = st.columns([3, 1])

    with col_a:
        fig = px.histogram(
            filtered_df,
            x=num_feature,
            color=filtered_df[TARGET_COL],
            marginal="box",
            opacity=0.7,
            barmode="overlay",
            title=f"{num_feature} 分布 (按 subscribe 着色)",
            labels={TARGET_COL: "认购"},
            color_discrete_map={"yes": "#2ca02c", "no": "#d62728"},
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        stats = filtered_df[num_feature].describe()
        st.markdown("**统计量**")
        st.metric("均值", f"{stats['mean']:.2f}")
        st.metric("中位数", f"{stats['50%']:.2f}")
        st.metric("标准差", f"{stats['std']:.2f}")
        st.metric("最小值", f"{stats['min']:.2f}")
        st.metric("最大值", f"{stats['max']:.2f}")
        st.metric("Q25", f"{stats['25%']:.2f}")
        st.metric("Q75", f"{stats['75%']:.2f}")

    # Side-by-side comparison
    st.markdown("---")
    st.subheader(f"{num_feature} — 认购 vs 未认购对比")

    yes_data = filtered_df[filtered_df[TARGET_COL] == "yes"][num_feature]
    no_data = filtered_df[filtered_df[TARGET_COL] == "no"][num_feature]

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("**yes (认购)**")
        if len(yes_data) > 0:
            st.dataframe(yes_data.describe().round(2), use_container_width=True)
    with col_d:
        st.markdown("**no (未认购)**")
        if len(no_data) > 0:
            st.dataframe(no_data.describe().round(2), use_container_width=True)

# ── Tab 3: Categorical Comparison ─────────────────────────────────────────────

with tab3:
    st.subheader("分类特征与认购率")

    cat_feature = st.selectbox(
        "选择一个分类特征",
        CATEGORICAL_COLS,
        key="cat_select",
    )

    # Subscription rate by category
    rate_df = (
        filtered_df.groupby(cat_feature)[TARGET_COL]
        .value_counts(normalize=False)
        .unstack(fill_value=0)
    )
    if "yes" in rate_df.columns:
        rate_df["认购率"] = (
            rate_df["yes"] / (rate_df["yes"] + rate_df["no"]) * 100
        )
    else:
        rate_df["认购率"] = 0
    rate_df = rate_df.reset_index().sort_values("认购率", ascending=False)

    col_a1, col_a2 = st.columns([2, 1])

    with col_a1:
        fig = px.bar(
            rate_df,
            x=cat_feature,
            y="认购率",
            title=f"各 {cat_feature} 分类的认购率 (%)",
            text_auto=".1f",
            color="认购率",
            color_continuous_scale="RdYlGn",
        )
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, use_container_width=True)

    with col_a2:
        st.markdown("**认购率排行**")
        st.dataframe(
            rate_df[[cat_feature, "认购率"]].style.format({"认购率": "{:.1f}%"}),
            use_container_width=True,
            hide_index=True,
        )

    # Stacked count chart
    st.markdown("---")
    st.subheader(f"{cat_feature} — 认购数量堆叠图")

    count_df = (
        filtered_df.groupby(cat_feature)[TARGET_COL]
        .value_counts()
        .unstack(fill_value=0)
        .reset_index()
    )
    for col_name in ["yes", "no"]:
        if col_name not in count_df.columns:
            count_df[col_name] = 0

    fig2 = px.bar(
        count_df,
        x=cat_feature,
        y=["no", "yes"],
        title=f"各 {cat_feature} 分类的认购数量",
        labels={"value": "数量", TARGET_COL: "认购", "variable": "认购"},
        color_discrete_map={"yes": "#2ca02c", "no": "#d62728"},
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── Tab 4: Scatter Plot ───────────────────────────────────────────────────────

with tab4:
    st.subheader("散点图")

    col_x1, col_x2 = st.columns(2)
    with col_x1:
        x_col = st.selectbox("X 轴", NUMERICAL_COLS, index=0, key="scatter_x")
    with col_x2:
        y_col = st.selectbox("Y 轴", NUMERICAL_COLS, index=1, key="scatter_y")

    # Sample for large datasets
    sample_size = min(len(filtered_df), 5000)
    scatter_df = filtered_df.sample(n=sample_size, random_state=42)

    fig = px.scatter(
        scatter_df,
        x=x_col,
        y=y_col,
        color=TARGET_COL,
        opacity=0.6,
        title=f"{x_col} vs {y_col} (按 subscribe 着色, 样本 {sample_size:,} 条)",
        color_discrete_map={"yes": "#2ca02c", "no": "#d62728"},
        marginal_x="histogram",
        marginal_y="histogram",
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 5: Correlation Heatmap ────────────────────────────────────────────────

with tab5:
    st.subheader("数值特征相关性热力图")

    corr_df = filtered_df[NUMERICAL_COLS].corr()

    fig = px.imshow(
        corr_df,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="数值特征 Pearson 相关系数矩阵",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Top correlations
    st.markdown("---")
    st.subheader("最强相关对 (|r| > 0.3)")

    pairs = []
    for i, col_i in enumerate(corr_df.columns):
        for j, col_j in enumerate(corr_df.columns):
            if i < j and abs(corr_df.loc[col_i, col_j]) > 0.3:
                pairs.append(
                    {
                        "特征 1": col_i,
                        "特征 2": col_j,
                        "相关系数": round(corr_df.loc[col_i, col_j], 4),
                    }
                )

    if pairs:
        pairs_df = pd.DataFrame(pairs).sort_values(
            "相关系数", key=abs, ascending=False
        )
        st.dataframe(pairs_df, use_container_width=True, hide_index=True)
    else:
        st.info("未发现 |r| > 0.3 的强相关对。")
