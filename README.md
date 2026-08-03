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

## 数据

来自 UCI Bank Marketing 数据集的变体,预测客户是否会认购定期存款。

- `data/train.csv` — 训练集(含标签 subscribe)
- `data/test.csv` — 测试集(无标签,用于预测演示)
