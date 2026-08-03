"""Bank Marketing Prediction — Streamlit main entry point.

Multi-page app:
- Home (this page): project overview and navigation
- pages/analysis.py: interactive data exploration
- pages/prediction.py: online subscription prediction
"""

import streamlit as st

st.set_page_config(
    page_title="Bank Marketing Prediction",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ────────────────────────────────────────────────────────────────────

st.sidebar.title("🏦 银行营销预测系统")
st.sidebar.markdown("---")

st.sidebar.markdown(
    """
**功能导航:**
- 🏠 **首页** — 项目概述
- 📊 **数据分析** — 交互式数据探索
- 🔮 **在线预测** — 客户认购预测
"""
)

st.sidebar.markdown("---")
st.sidebar.caption("技术栈: Python 3.11 · Streamlit · scikit-learn")
st.sidebar.caption(f"端口: 8004")

# ── Main content ───────────────────────────────────────────────────────────────

st.title("🏦 银行营销预测系统")
st.subheader("Bank Marketing Subscription Prediction")

st.markdown("---")

# Two-column layout
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📊 数据分析")
    st.markdown(
        """
        交互式探索银行电话营销数据:
        - 数据总览与统计摘要
        - 数值特征分布直方图
        - 分类特征认购率对比
        - 散点图与相关性热力图
        - 原始数据表格浏览
        """
    )
    if st.button("进入数据分析 →", key="goto_analysis"):
        st.switch_page("pages/analysis.py")

with col2:
    st.markdown("### 🔮 在线预测")
    st.markdown(
        """
        基于机器学习模型的认购预测:
        - 训练 Random Forest 分类模型
        - 表单输入客户特征实时预测
        - 批量 CSV 上传预测
        - 查看模型性能指标(AUC/F1)
        """
    )
    if st.button("进入在线预测 →", key="goto_prediction"):
        st.switch_page("pages/prediction.py")

st.markdown("---")

# Data overview
st.markdown("### 📁 数据集概览")

col_a, col_b = st.columns(2)
with col_a:
    st.metric("训练集", "22,500 条 × 22 列", help="含 subscribe 标签")
with col_b:
    st.metric("测试集", "7,500 条 × 21 列", help="无标签,用于预测演示")

st.markdown(
    """
**特征说明**: 21 个输入特征包含客户个人信息(年龄、职业、婚姻、学历)、
联系方式(电话/手机)、营销活动信息(联系次数、距上次联系天数)、
宏观经济指标(就业率、消费指数、利率等)。

**预测目标**: 客户是否会认购定期存款(subscribe: yes/no)
"""
)

st.markdown("---")
st.caption("📘 基于 UCI Bank Marketing 数据集 | 仅用于教学演示")
