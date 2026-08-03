# PROGRESS · bank-marketing-prediction 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的"存档点"。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-08-03 · by AI)

- **阶段**:`第①步完成 — 仓库与项目骨架已就绪,等待进入第②步`
- **上一步完成**:创建 GitHub 仓库、初始化项目骨架(目录/依赖/Dockerfile/CI)、首次提交并推送 main。
- **下一步 (TODO 第一条)**:开 feature 分支 `feature/1-project-init`。
- **阻塞项**:无(本项目仅 CI,无需配置 SSH Secrets;如后续需要 CD 再加)。

---

## 待办清单 (TODO,按优先级)

### 阶段 0: 需求确认(当前)
- [ ] 用户审阅 `standards/00-project-context.md`(项目上下文)
- [ ] 用户审阅 `standards/01-requirements.md`(需求与验收标准)
- [ ] 用户确认后,进入六步交付流程

### 第①步:建仓 + 项目骨架
- [ ] 用 `gh` 创建 GitHub 仓库 `bank-marketing-prediction`
- [ ] 撰写 `.gitignore`(排除 `__pycache__/`、`.pkl`、`.joblib`、`models/*` 除 `.gitkeep`)
- [ ] 创建最小项目骨架目录(`app/`、`tests/`、`models/`)
- [ ] 编写 `requirements.txt`(streamlit, pandas, numpy, scikit-learn, plotly, joblib)
- [ ] 编写 `requirements-dev.txt`(pytest, pytest-cov, ruff)
- [ ] 编写 `Dockerfile`(Python 3.11-slim, 安装依赖, EXPOSE 8501, CMD streamlit run)
- [ ] 编写 `.github/workflows/ci.yml`(ruff format/check + pytest --cov + docker build)
- [ ] ✋ 确认门 1:报仓库地址,提示配置 Secrets(如需要)

### 第②步:开 feature 分支
- [ ] 从 `main` 切出 `feature/1-project-init` 分支
- [ ] ✋ 确认门 2:报分支名

### 第③步:逐模块开发 + 进度汇报
- [ ] **模块 A — 数据加载与预处理** (`app/utils/data_loader.py` + tests)
- [ ] **模块 B — 模型训练** (`app/models/train.py` + tests)
- [ ] **模块 C — 预测推理** (`app/models/predict.py` + tests)
- [ ] **模块 D — Streamlit 入口与导航** (`app/main.py`)
- [ ] **模块 E — 数据分析页面** (`app/pages/analysis.py` + tests)
- [ ] **模块 F — 在线预测页面** (`app/pages/prediction.py` + tests)
- [ ] **模块 G — Dockerfile 验证与 README**
- [ ] ✋ 确认门 3(每个模块):汇报进度 → 更新本文件

### 第④步:本地 CI 自检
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
