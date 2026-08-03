# PROGRESS · bank-marketing-prediction 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的"存档点"。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-08-03 · by AI)

- **阶段**:`第③步完成 — 7 个模块全部开发完毕,进入第④步本地 CI 自检`
- **上一步完成**:模块 A~G 全部实现(数据加载/模型训练/预测推理/Streamlit 入口/分析页面/预测页面/Dockerfile)。
- **下一步 (TODO 第一条)**:执行第④步本地 CI 自检(ruff format + ruff check + pytest --cov)。
- **阻塞项**:无。

---

## 待办清单 (TODO,按优先级)

### ✅ 阶段 0-3: 已完成
- [x] 用户审阅并确认需求文档
- [x] 第①步:建仓 + 项目骨架 — GitHub: `Mercuryo10/bank-marketing-prediction`
- [x] 第②步:开 feature 分支 `feature/1-project-init`
- [x] 模块 A — 数据加载与预处理 (27 tests)
- [x] 模块 B — 模型训练 (17 tests, AUC 0.78)
- [x] 模块 C — 预测推理 (14 tests)
- [x] 模块 D — Streamlit 入口与导航 (8 tests)
- [x] 模块 E — 数据分析页面 (5 tabs, plots)
- [x] 模块 F — 在线预测页面 (training + single + batch)
- [x] 模块 G — Dockerfile + README + pyproject.toml

### 第④步:本地 CI 自检 (当前)
- [ ] `ruff format --check .` 通过
- [ ] `ruff check .` 通过
- [ ] `pytest --cov=app --cov-fail-under=70` 通过
- [ ] 模型训练并验证 AUC ≥ 0.70
- [ ] ✋ 确认门 4:汇报自检结果

### 第⑤步:触发 PR
- [ ] `git push` 分支
- [ ] `gh pr create` 发起 PR
- [ ] CI 在 PR 上复检,确认全绿
- [ ] ✋ 确认门 5:报 PR 链接 + CI 状态

### 第⑥步:人工审核 → 合并 → 本地部署
- [ ] ✋ AI 硬停,等待人工 Review + Merge
- [ ] 合并后本地 `docker build -t bank-marketing .`
- [ ] `docker run -d --name bank-marketing -p 8004:8501 bank-marketing`
- [ ] 健康检查 `curl http://localhost:8004/_stcore/health`
- [ ] 发送 URL `http://localhost:8004` 给用户验证
- [ ] ✋ 确认门 6:汇报部署结果与访问地址

---

## 关键决策记录 (ADR)

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-08-03 | 技术栈:Python 3.11 + Streamlit + scikit-learn + Docker,端口 8004 | 课程指定 |
| 2026-08-03 | 仅做 CI 不做 CD,本地 Docker 部署 | 课程目标为本地部署验证 |
| 2026-08-03 | 模型质量门禁 AUC ≥ 0.70,CI 告警但不阻塞 | 银行营销数据本身预测难度较高,0.70 为合理基线 |
| 2026-08-03 | `models/` 目录通过 `.gitignore` 排除模型产物 | 二进制大文件不进 Git |
| 2026-08-03 | 覆盖率阈值 70%(非 80%) | ML 项目包含较多难以单测的 UI/可视化代码 |

---

## 已知坑 (GOTCHAS)

_暂无(项目尚未开工)_

---

## 里程碑 (DONE)

- [x] 第①步:建仓 — GitHub 仓库 `Mercuryo10/bank-marketing-prediction` 已创建,项目骨架已推送 main
