# Bank Marketing Prediction

基于银行电话营销数据的交互式数据分析与在线认购预测 Web 应用。

## 功能

1. **数据分析交互页面** — 多维度可视化探索银行营销数据(分布、相关性、转化率)
2. **在线预测系统** — 离线训练模型 + 表单输入客户特征 → 实时预测是否会认购定期存款

## 技术栈

Python 3.11 · Streamlit · scikit-learn · plotly · pytest · ruff · Docker

## 本地运行

```bash
# 安装依赖
pip install -r requirements.txt -r requirements-dev.txt

# 启动应用
streamlit run app/main.py

# 访问 http://localhost:8501
```

## Docker 部署

```bash
docker build -t bank-marketing .
docker run -d --name bank-marketing -p 8004:8501 bank-marketing
# 访问 http://localhost:8004
```

## 项目结构

```text
├── app/                # Streamlit 应用源码
│   ├── main.py         # 入口与路由
│   ├── pages/          # 各页面模块
│   ├── models/         # ML 训练与推理
│   └── utils/          # 工具函数
├── data/               # 数据集
├── models/             # 训练产出的模型文件(不提交)
├── tests/              # 测试
├── standards/          # 项目规范与进度
└── .github/workflows/  # CI 配置
```

## 测试与代码质量

```bash
# 格式检查
ruff format --check .

# 静态检查
ruff check .

# 运行测试(含覆盖率,阈值 70%)
pytest --cov=app --cov-fail-under=70
```

## 数据

来自 UCI Bank Marketing 数据集的变体,预测客户是否会认购定期存款。

- `data/train.csv` — 训练集,22,500 条 × 22 列(含标签 `subscribe`)
- `data/test.csv` — 测试集,7,500 条 × 21 列(无标签,用于预测演示)

**特征**: 21 个输入特征(年龄/职业/婚姻/学历/联系方式/营销活动次数/宏观经济指标等),1 个二分类目标(`subscribe`: yes/no)。

## 模型

- **算法**: Random Forest (100 trees, max_depth=15, class_weight=balanced)
- **质量门禁**: AUC ≥ 0.70 (CV 5-fold)
- **模型文件**: `models/model.pkl` (不提交 Git)
