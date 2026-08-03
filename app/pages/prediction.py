"""Page 2: Online Subscription Prediction."""

import io

import pandas as pd
import streamlit as st

from app.models.predict import (
    get_model_info,
    predict_batch,
    predict_single,
)
from app.models.train import save_model, train_model
from app.utils.data_loader import CATEGORICAL_COLS, NUMERICAL_COLS, load_train_data

# ── Page config ────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="在线预测 — Bank Marketing",
    page_icon="🔮",
    layout="wide",
)

st.title("🔮 在线认购预测")
st.caption("基于机器学习模型预测客户是否会认购定期存款")

# ── Sidebar: Model training ────────────────────────────────────────────────────

st.sidebar.header("🤖 模型管理")

model_info = get_model_info()

if model_info["trained"]:
    st.sidebar.success("✅ 模型已训练")
    metrics = model_info["metrics"]
    st.sidebar.markdown("**性能指标**")
    for k, v in metrics.items():
        st.sidebar.metric(k, f"{v:.4f}" if isinstance(v, float) else str(v))
else:
    st.sidebar.warning("⚠️ 模型尚未训练")

if st.sidebar.button("🔄 训练模型", use_container_width=True, type="primary"):
    with st.sidebar:
        with st.spinner("正在训练模型..."):
            result = train_model()
            save_model(result["model"], result["preprocessors"], result["metrics"])
            metrics = result["metrics"]
        st.success("训练完成!")
        st.metric("AUC", f"{metrics['auc']:.4f}")
        st.metric("F1", f"{metrics['f1']:.4f}")
        st.metric("CV AUC", f"{metrics['cv_auc_mean']:.4f} ± {metrics['cv_auc_std']:.4f}")
        st.rerun()

# ── Load data for dropdown options ─────────────────────────────────────────────


@st.cache_data
def get_unique_values():
    """Get unique values for each categorical feature from training data."""
    df = load_train_data()
    options = {}
    for col in CATEGORICAL_COLS:
        if col in df.columns:
            options[col] = sorted(df[col].dropna().unique().tolist())
    return options


@st.cache_data
def get_num_ranges():
    """Get min/max for each numerical feature."""
    df = load_train_data()
    ranges = {}
    for col in NUMERICAL_COLS:
        if col in df.columns:
            vals = df[col].dropna()
            ranges[col] = (float(vals.min()), float(vals.max()), float(vals.mean()))
    return ranges


cat_options = get_unique_values()
num_ranges = get_num_ranges()

# ── Tabs ───────────────────────────────────────────────────────────────────────

tab_single, tab_batch = st.tabs(["👤 单条预测", "📦 批量预测"])

# ── Single Prediction Form ─────────────────────────────────────────────────────

with tab_single:
    st.subheader("客户特征输入")

    if not model_info["trained"]:
        st.warning("⚠️ 模型尚未训练,请先在左侧边栏点击「训练模型」按钮。")
    else:
        st.info("请填写以下客户特征,然后点击「预测」按钮。")

        # Form is split into groups for better UX
        with st.form("prediction_form"):
            # Group 1: Personal info
            st.markdown("**个人信息**")
            col1, col2, col3 = st.columns(3)
            with col1:
                age = st.number_input("年龄 (age)", min_value=17, max_value=98, value=40)
                job = st.selectbox("职业 (job)", cat_options["job"])
            with col2:
                marital = st.selectbox("婚姻状况 (marital)", cat_options["marital"])
                education = st.selectbox("学历 (education)", cat_options["education"])
            with col3:
                default = st.selectbox("信用违约 (default)", cat_options["default"])
                housing = st.selectbox("住房贷款 (housing)", cat_options["housing"])

            st.markdown("**联系方式**")
            col4, col5, col6 = st.columns(3)
            with col4:
                loan = st.selectbox("个人贷款 (loan)", cat_options["loan"])
                contact = st.selectbox("联系方式 (contact)", cat_options["contact"])
            with col5:
                month = st.selectbox("联系月份 (month)", cat_options["month"])
                day_of_week = st.selectbox("联系星期 (day_of_week)", cat_options["day_of_week"])
            with col6:
                duration = st.number_input(
                    "通话时长秒 (duration)",
                    min_value=0,
                    max_value=5000,
                    value=300,
                )

            st.markdown("**营销活动**")
            col7, col8, col9 = st.columns(3)
            with col7:
                campaign = st.number_input(
                    "本次活动联系次数 (campaign)",
                    min_value=0,
                    max_value=50,
                    value=1,
                )
            with col8:
                pdays = st.number_input(
                    "距上次联系天数 (pdays)",
                    min_value=0,
                    max_value=999,
                    value=999,
                )
            with col9:
                previous = st.number_input(
                    "之前联系次数 (previous)",
                    min_value=0,
                    max_value=10,
                    value=0,
                )
                poutcome = st.selectbox("上次活动结果 (poutcome)", cat_options["poutcome"])

            st.markdown("**宏观经济指标**")
            col10, col11, col12 = st.columns(3)
            with col10:
                emp_var_rate = st.number_input(
                    "就业变化率 (emp_var_rate)",
                    min_value=-3.5,
                    max_value=2.0,
                    value=-1.8,
                    step=0.1,
                    format="%.1f",
                )
                cons_price_index = st.number_input(
                    "消费价格指数 (cons_price_index)",
                    min_value=85.0,
                    max_value=100.0,
                    value=93.0,
                    step=0.1,
                    format="%.2f",
                )
            with col11:
                cons_conf_index = st.number_input(
                    "消费信心指数 (cons_conf_index)",
                    min_value=-55.0,
                    max_value=-25.0,
                    value=-36.0,
                    step=0.1,
                    format="%.1f",
                )
                lending_rate3m = st.number_input(
                    "3个月利率 (lending_rate3m)",
                    min_value=0.0,
                    max_value=6.0,
                    value=3.5,
                    step=0.01,
                    format="%.2f",
                )
            with col12:
                nr_employed = st.number_input(
                    "就业人数 (nr_employed)",
                    min_value=4800.0,
                    max_value=5300.0,
                    value=5000.0,
                    step=1.0,
                    format="%.1f",
                )

            submitted = st.form_submit_button("🔮 预测", type="primary", use_container_width=True)

            if submitted:
                input_dict = {
                    "age": age,
                    "job": job,
                    "marital": marital,
                    "education": education,
                    "default": default,
                    "housing": housing,
                    "loan": loan,
                    "contact": contact,
                    "month": month,
                    "day_of_week": day_of_week,
                    "duration": duration,
                    "campaign": campaign,
                    "pdays": pdays,
                    "previous": previous,
                    "poutcome": poutcome,
                    "emp_var_rate": emp_var_rate,
                    "cons_price_index": cons_price_index,
                    "cons_conf_index": cons_conf_index,
                    "lending_rate3m": lending_rate3m,
                    "nr_employed": nr_employed,
                }

                with st.spinner("预测中..."):
                    try:
                        result = predict_single(input_dict)
                    except Exception as e:
                        st.error(f"预测失败: {e}")
                        st.stop()

                st.markdown("---")
                st.subheader("预测结果")

                res_col1, res_col2, res_col3 = st.columns(3)

                is_yes = result["subscribe"] == "yes"
                with res_col1:
                    if is_yes:
                        st.success("### ✅ 会认购")
                    else:
                        st.error("### ❌ 不会认购")
                with res_col2:
                    st.metric("认购概率", result["probability_pct"])
                with res_col3:
                    st.metric(
                        "置信度",
                        result["probability_pct"]
                        if is_yes
                        else f"{(1 - result['probability']) * 100:.1f}%",
                    )

# ── Batch Prediction ───────────────────────────────────────────────────────────

with tab_batch:
    st.subheader("批量预测")

    if not model_info["trained"]:
        st.warning("⚠️ 模型尚未训练,请先在左侧边栏点击「训练模型」按钮。")
    else:
        st.markdown(
            """
        上传包含客户特征的 CSV 文件进行批量预测。
        文件需包含与训练数据相同的特征列(不含 `id` 和 `subscribe`)。
        """
        )

        uploaded_file = st.file_uploader(
            "选择 CSV 文件",
            type=["csv"],
            help="文件需包含 21 个特征列",
        )

        if uploaded_file is not None:
            try:
                input_df = pd.read_csv(uploaded_file)
                st.info(f"已加载 {len(input_df):,} 条记录, {len(input_df.columns)} 列。")

                if st.button("🚀 开始批量预测", type="primary"):
                    with st.spinner(f"正在预测 {len(input_df):,} 条记录..."):
                        try:
                            result_df = predict_batch(input_df)
                        except ValueError as e:
                            st.error(f"数据格式错误: {e}")
                            st.stop()

                    st.success(f"预测完成! 共处理 {len(result_df):,} 条。")

                    # Show summary
                    if "subscribe_pred" in result_df.columns:
                        yes_count = (result_df["subscribe_pred"] == "yes").sum()
                        yes_pct = yes_count / len(result_df) * 100
                        col_a, col_b = st.columns(2)
                        col_a.metric("预计认购", f"{yes_count:,} 人")
                        col_b.metric("认购率", f"{yes_pct:.1f}%")

                    # Result table
                    st.subheader("预测结果")
                    display_cols = ["subscribe_pred", "probability", "probability_pct"] + [
                        c
                        for c in result_df.columns
                        if c not in ("subscribe_pred", "probability", "probability_pct")
                    ]
                    display_cols = [c for c in display_cols if c in result_df.columns]
                    st.dataframe(
                        result_df[display_cols],
                        use_container_width=True,
                        hide_index=True,
                    )

                    # Download
                    csv_buffer = io.StringIO()
                    result_df.to_csv(csv_buffer, index=False)
                    st.download_button(
                        label="📥 下载预测结果 CSV",
                        data=csv_buffer.getvalue(),
                        file_name="prediction_results.csv",
                        mime="text/csv",
                    )

            except Exception as e:
                st.error(f"读取文件失败: {e}")
