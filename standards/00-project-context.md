# 00 · 项目上下文 〔本项目活记忆 · AI 维护〕

> **作用**:这是项目的"身份档案"。AI 接管项目时先读这里,了解项目目标、技术栈、目录、部署取值。
> **更新时机**:架构、技术栈、目录结构、端口、部署目录、重要约束变化时更新。

---

## 1. 项目是什么

- **项目名称**:`bank-marketing-prediction`
- **一句话目标**:基于银行电话营销数据,提供交互式数据分析与在线认购预测的 Web 应用。
- **使用者/受益者**:银行业务分析师、营销人员 — 用于探索历史营销数据、预测新客户是否会认购定期存款。
- **核心功能**:
  - **数据分析交互页面**:对银行营销数据进行多维度可视化探索(分布、相关性、转化漏斗等)。
  - **在线预测系统**:基于历史数据离线训练分类模型,用户通过表单点选输入客户特征,实时返回认购预测结果(会/不会)及置信度。
- **输入/数据**(如有):
  - `data/train.csv` — 训练集(含标签 `subscribe`),约 22,500 条,22 列。**已入库 Git(公开教学数据)**。
  - `data/test.csv` — 测试集(无标签,仅用于预测演示),约 8,250 条,21 列(缺 `subscribe`)。**已入库 Git(公开教学数据)**。
  - 数据来源:UCI Bank Marketing 数据集变体,公开可用,无敏感信息。

## 2. 技术栈

| 层 | 选型 | 理由 |
|---|---|---|
| 语言/运行时 | Python 3.11 | 课程指定版本;ML 生态成熟 |
| Web/应用框架 | Streamlit | 课程指定;纯 Python 即可构建数据交互页面,适合快速原型与 ML 演示 |
| 数据处理 | pandas, numpy | 数据分析与特征工程标准工具 |
| 可视化 | plotly / altair | Streamlit 原生支持,交互式图表 |
| 机器学习 | scikit-learn | 分类模型训练(逻辑回归/随机森林等),模型持久化(joblib/pickle) |
| 测试 | pytest | 课程指定;Python 标准测试框架 |
| 格式/静态检查 | ruff | 课程指定;快速 Python linter + formatter |
| 打包/运行 | Docker | 课程指定;本地部署以容器方式运行 |
| CI/CD | GitHub Actions | 仅 CI(Python 3.11 + ruff + pytest),不做 CD,本地部署 |

## 3. 目录地图

```text
bank-marketing-prediction/
├── standards/                    # AI 项目记忆与通用规范
├── data/                         # 数据集(train.csv / test.csv)
├── app/                          # Streamlit 应用源码
│   ├── __init__.py
│   ├── main.py                   # Streamlit 入口,多页面路由
│   ├── pages/                    # Streamlit 各页面模块
│   │   ├── __init__.py
│   │   ├── analysis.py           # 页面1: 数据分析
│   │   └── prediction.py         # 页面2: 在线预测
│   ├── models/                   # ML 模型训练与推理
│   │   ├── __init__.py
│   │   ├── train.py              # 离线训练脚本
│   │   └── predict.py            # 推理/预测逻辑
│   └── utils/                    # 工具函数
│       ├── __init__.py
│       └── data_loader.py        # 数据加载与预处理
├── models/                       # 训练产出的模型文件(不提交 Git)
│   └── .gitkeep
├── tests/                        # 测试目录
│   ├── __init__.py
│   ├── test_data_loader.py
│   ├── test_train.py
│   ├── test_predict.py
│   └── test_pages.py
├── requirements.txt              # 生产运行依赖
├── requirements-dev.txt          # CI/本地检查依赖
├── Dockerfile                    # 容器构建
├── .github/workflows/
│   └── ci.yml                    # CI 流水线(ruff + pytest)
├── .gitignore
└── README.md
```

> 新增目录前先更新本节,避免项目越做越散。

## 4. 质量门槛

| 类型 | 本项目标准 |
|---|---|
| 格式检查 | `ruff format --check .` |
| 静态检查 | `ruff check .` |
| 单元测试 | `pytest` |
| 覆盖率 | `pytest --cov=app --cov-fail-under=70` |
| 模型质量门禁 | AUC ≥ 0.70(训练后自动检查,不达标 CI 告警但不阻塞) |
| 构建 | `docker build .`(仅 CI 执行,本地不强制) |

## 5. 不变约束

- 密钥、密码、私钥、Token **绝不写进代码或文档**,只进 GitHub Secrets / 环境变量。
- 大文件、数据集、模型产物是否进 Git,必须在本节写清楚;默认不进 Git。
  - **数据**:`data/` 目录已入库(公开教学数据,总大小 ~3MB)。
  - **模型产物**:`models/` 目录不提交 Git(通过 `.gitignore` 排除 `.pkl`/`.joblib` 文件)。
- `main` 分支受保护,日常开发必须走 feature 分支 + PR。
- CI 红灯不合并。
- 本项目仅做 CI,不做 CD(本地 Docker 部署,不推远程服务器)。

## 6. 部署/CI 占位符取值

> `guides/` 和 workflow 里的通用占位符,在本项目里的真实值只写这里。

| 占位符 | 本项目取值 | 说明 |
|---|---|---|
| `<APP>` | `bank-marketing` | 应用名/镜像名/容器名 |
| `<DEPLOY_DIR>` | `/opt/bank-marketing` | 服务器部署目录(仅占位,本地部署不用) |
| `<PORT>` | `8004` | 服务端口(课程指定) |
| `<PYVER>` | `3.11` | Python 版本 |
| `<HEALTHCHECK>` | `/_stcore/health` | Streamlit 内置健康检查端点 |
| `<SSH_USER>` | `root` | 部署用户(仅占位) |
| `<SSH_HOST>` | `localhost` | 本地部署 |
