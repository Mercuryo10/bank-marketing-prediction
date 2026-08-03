# 01 · 需求 / 活 PRD 〔本项目活记忆 · AI 维护〕

> **作用**:这是本项目唯一的需求文档。所有新功能、缺陷、技术债都追加到这里,不要另起多个 PRD 文件。
> **更新时机**:每次有新需求、需求变更、验收标准变化时更新。

---

## 1. 需求来源

| 类型 | 来源 | 进入方式 |
|---|---|---|
| 功能需求 Feature | 用户 / 课程需求 | 写成用户故事 |
| 缺陷 Bug | 测试 / 上线日志 / 用户反馈 | 写复现步骤和期望结果 |
| 技术债 Tech Debt | 开发 / Review / CI/CD 故障 | 写影响和修复目标 |

---

## 2. Issue 生命周期

| 阶段 | 状态 | 动作 |
|---|---|---|
| 提出 | Open | 写清场景、目标、验收标准 |
| 排期 | Backlog / Todo | 决定优先级和负责人 |
| 开发 | In Progress | 从 main 开 feature 分支 |
| 评审 | In Review | 提 PR,等待 CI 和 Review |
| 合并 | Done | PR 合并 main,自动关闭 Issue |
| 验收 | Verified | 按验收标准确认 |

**追踪规则**:分支名带 Issue 号,PR 描述写 `closes #<编号>`。

---

## 3. 用户故事模板

```text
### US-<编号> <一句话标题> · 状态: Backlog
作为 <角色>,
我想要 <能力>,
以便 <价值>。

验收标准:
- AC1: Given <前提>,When <动作>,Then <可验证结果>。
- AC2: <补充标准>

技术备注:
- <可选:约束、边界、风险>
```

---

## 4. 需求清单

### US-1 初始化项目工程化与 CI · 状态: Todo

作为 **项目开发者**,
我想要 项目具备基础工程结构、测试与 CI 流水线,
以便 后续每次开发都能自动检查代码质量,保障项目可维护。

验收标准:
- AC1: Given 空仓库, When 初始化项目结构, Then 目录地图与 `00-project-context.md` 一致(含 `app/`、`tests/`、`data/`、`models/`、`standards/`)。
- AC2: Given 项目已初始化, When 推送 feature 分支并创建 PR, Then CI 自动运行 `ruff format --check .`、`ruff check .`、`pytest --cov=app --cov-fail-under=70`,全部通过。
- AC3: Given Dockerfile 存在, When CI 执行 `docker build .`, Then 镜像构建成功。
- AC4: Given CI 全绿, When 合并 PR 到 main, Then main 分支始终处于可部署状态。
- AC5: Given 项目根目录, When 执行 `pip install -r requirements.txt -r requirements-dev.txt`, Then 本地可完整运行应用与测试。

技术备注:
- 本地不强制 Docker,CI 负责 `docker build`。
- 仅 CI,不做 CD(本地手动 `docker run` 部署)。

---

### US-2 数据分析交互页面 · 状态: Todo

作为 **银行业务分析师**,
我想要 在浏览器中交互式探索银行营销数据,
以便 快速了解客户特征分布、认购转化规律,为营销策略提供数据支撑。

验收标准:
- AC1: Given 打开应用首页(数据分析页面), When 页面加载完成, Then 显示数据总览(总行数、总列数、认购率、各字段类型及示例值)。
- AC2: Given 数据分析页面, When 用户选择某个数值特征(如 age / duration), Then 显示该特征的分布直方图及基础统计量(均值、中位数、标准差、四分位数)。
- AC3: Given 数据分析页面, When 用户选择某个分类特征(如 job / marital / education), Then 显示该特征的柱状图及各分类的认购率对比。
- AC4: Given 数据分析页面, When 用户选择两个数值特征, Then 显示二者散点图(按 subscribe 着色),直观展示认购/未认购的分布差异。
- AC5: Given 数据分析页面, When 用户选择相关性热力图视图, Then 显示数值特征间的相关系数矩阵热力图。
- AC6: Given 数据分析页面, When 用户通过侧边栏切换日期/月份筛选条件, Then 页面数据与图表按筛选条件动态更新。
- AC7: Given 数据分析页面, When 用户点击"原始数据"标签, Then 显示可排序、可搜索的原始数据表格。

技术备注:
- 使用 Streamlit 原生组件 + plotly 图表。
- 数据加载使用缓存(`@st.cache_data`)避免重复读取。
- 页面文件:`app/pages/analysis.py`。

---

### US-3 在线认购预测系统 · 状态: Todo

作为 **银行业务人员**,
我想要 通过简单的表单点选输入客户特征,实时获得该客户是否会认购定期存款的预测结果,
以便 在日常工作中快速筛选高意向客户,提升营销效率。

验收标准:
- AC1: Given 训练数据 `data/train.csv`, When 运行离线训练脚本, Then 产出序列化模型文件(如 `models/model.pkl`)并打印 AUC 指标(AUC ≥ 0.70)。
- AC2: Given 训练的模型 AUC ≥ 0.70, When 训练完成, Then 自动将模型文件保存到 `models/` 目录,且模型文件被 `.gitignore` 排除不提交。
- AC3: Given 在线预测页面, When 页面加载且模型文件存在, Then 显示客户特征输入表单,所有输入字段为下拉选择或数值输入,默认值合理。
- AC4: Given 用户填写完整表单并点击"预测"按钮, When 所有输入合法, Then 页面显示预测结果("会认购"/"不会认购")及预测概率(置信度),并用颜色区分正负结果。
- AC5: Given 用户提交表单, When 某字段未填写或值不合法, Then 页面显示具体字段的校验错误提示,不发起预测。
- AC6: Given 模型文件尚未训练(不存在), When 用户进入预测页面, Then 页面显示友好提示"请先训练模型",并提供跳转/引导。
- AC7: Given 预测页面, When 用户在侧边栏上传新的 CSV 批量预测文件(含相同特征列), Then 页面批量预测并展示结果表格(含每行预测结果与概率),支持下载预测结果 CSV。
- AC8: Given 预测页面, When 用户点选各特征输入框, Then 所有分类字段(如 job / marital / education / housing / loan 等)以中文或英文标签的下拉菜单展示,数值字段以滑块或数字输入框展示。

技术备注:
- 分类模型推荐:随机森林或逻辑回归(scikit-learn),优先保证可解释性和稳定性。
- 离线训练脚本:可在 Streamlit 页面内触发训练,也可作为独立 CLI 脚本(`app/models/train.py`)。
- 特征字段对照(21 个特征):age, job, marital, education, default, housing, loan, contact, month, day_of_week, duration, campaign, pdays, previous, poutcome, emp_var_rate, cons_price_index, cons_conf_index, lending_rate3m, nr_employed。
- 目标变量:subscribe(yes/no)。
- 页面文件:`app/pages/prediction.py`。

---

## 5. 非功能需求

- **安全**:密钥只进 Secrets,不进 Git(本项目无远程部署密钥需求)。
- **可维护**:一需求一小 PR,避免大爆炸式提交;PR 尽量 < 400 行。
- **可测试**:核心逻辑(数据加载、特征预处理、模型训练、预测推理)必须有单元测试。
- **可部署**:本地 `docker run -p 8004:8501` 启动后,`curl http://localhost:8004/_stcore/health` 返回 200。
- **性能**:Streamlit 页面首次加载 ≤ 5 秒(含数据加载与缓存预热);单条预测响应 ≤ 1 秒。
- **兼容性**:支持 Windows 本地运行(Docker Desktop 或直接 `streamlit run`)。
