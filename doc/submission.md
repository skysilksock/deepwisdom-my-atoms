# Atoms Demo — ROOT AI Native 全栈工程师笔试提交

> **候选人：** 方玮懿
> **提交日期：** 2026-05-26
> **AI 工具：** Codex CLI (OpenAI)

---

## 一、项目概述

Atoms Demo 是一个 AI 驱动的应用生成平台。用户通过自然语言描述需求，AI 自动完成需求澄清并生成可运行的 Vue3 前端应用，支持在浏览器中实时预览和代码编辑。

### 核心能力

- **AI 对话**：基于 DeepSeek API 的 SSE 流式对话，Markdown 渲染
- **需求澄清**：AI 主动通过交互式问卷确认需求细节，而非盲目生成
- **代码生成**：AI 生成单文件 HTML（Vue3 CDN），即时可用
- **实时预览**：ifram srcdoc 内联渲染，零网络延迟
- **代码编辑**：Monaco Editor 支持查看和编辑生成代码
- **Skill 系统**：`/design` `/game` `/tool` `/dashboard` `/form` 五种模式 **（特色）**
- **数据持久化**：SQLite 存储用户、会话、消息、项目
- **用户隔离**：唯一标识登录，会话级数据隔离

---

## 二、技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | Vue 3 + Vite + Naive UI | SPA，白色简约风格 |
| 状态管理 | Pinia | 会话/消息/项目状态 |
| 代码编辑器 | Monaco Editor | 预览面板 Code Tab |
| Markdown | marked + highlight.js | 200ms 防抖渲染 |
| 后端 | Python + FastAPI | REST API + SSE 流式 |
| AI | DeepSeek (OpenAI 兼容) | 通过 config.yaml 配置 |
| 数据库 | SQLite | WAL 模式，外键约束 |
| 字体 | DM Sans + DM Mono | Google Fonts |

---

## 三、实现思路与关键取舍

### 3.1 架构取舍

**为什么选择单文件 HTML 生成而非完整项目？**
- Vibe Coding 场景下用户需即时看到效果，单文件 HTML + Vue3 CDN 可被 iframe srcdoc 零延迟渲染
- 避免了 Vite dev server / npm install 等构建步骤，大幅降低复杂度
- Demo 阶段足够证明核心能力，完整项目生成可作为后续扩展

**为什么 iframe 用 srcdoc 而非 src？**
- `src` 需要经过 Vite proxy → FastAPI → DB 查询，5 层链路任一环节出问题预览即失败
- `srcdoc` 直接从 Pinia store 读取 HTML 内联渲染，零网络请求，彻底消除字段名不匹配、auth 失败、代理异常等问题

### 3.2 核心设计决策

**交互式问卷（Questionnaire）**
- System Prompt 要求 AI 在 ```questionnaire JSON 代码块中输出结构化问卷
- 前端解析 JSON 渲染为 select / multi-select / text 表单
- 用户提交后答案以 `_hidden` 消息发送，AI 回复合并到上一气泡（无缝体验）

**Skill 系统**
- 参考 Claude Code 和 Codex CLI 的 `/command` 模式
- Skill 定义存储在 `server/skills/*.yaml`，prompt_append 动态注入 System Prompt
- 每个 skill 绑定到会话级别，持久化存储

**SSE 防抖**
- AI 流式推送时前端以 200ms 间隔批量渲染 Markdown，避免高频 DOM 更新导致卡顿

### 3.3 工程实践

- **单一数据源**：Pinia store 统一管理会话/消息/项目状态
- **关注点分离**：API 封装层、composables（useSSE / useMarkdown）、组件层清晰分层
- **防御性编程**：PreviewPanel 兼容 `id` 和 `project_id` 双字段名、iframe 无 sandbox 限制
- **渐进增强**：欢迎页 → 需求澄清 → 代码生成 → 建议提问，完整闭环

---

## 四、完成程度

### ✅ 已完成

| 功能 | 状态 |
|------|------|
| 用户登录（唯一标识） | ✅ |
| 会话管理（创建/重命名/删除/切换） | ✅ |
| AI 对话（SSE 流式 + Markdown 渲染） | ✅ |
| 交互式需求问卷 | ✅ |
| 代码生成 + 实时预览 | ✅ |
| Monaco Editor 代码编辑 | ✅ |
| Skill 系统（5 种模式） | ✅ |
| 欢迎页建议提问 | ✅ |
| AI 回复后跟进建议 | ✅ |
| 侧栏折叠 | ✅ |
| 数据持久化（SQLite） | ✅ |

### ⏳ 未完成（Demo 范围外）

| 功能 | 优先级 | 说明 |
|------|--------|------|
| 用户认证（密码/JWT） | P2 | Demo 用唯一标识即可，生产需完整认证 |
| 生成完整 Vue 项目（多文件） | P1 | 当前单文件 HTML，可扩展为多文件 + npm build |
| 多语言扩展 | P1 | 添加其他类型如Windows应用、Unity游戏支持 |
| Multi-Agent支持 | P0 | 支持多Agent分工，以不同角色视角完成项目 |
| 项目版本管理 | P2 | 支持回退到历史生成版本 |
| 协作/分享 | P3 | 多人协作编辑、分享预览链接 |
| 更多 Skill | P2 | 通过 `.yaml` 文件可无限扩展 |
| 移动端适配 | P2 | 当前桌面优先 |

---

## 五、扩展计划

如果继续投入时间，按优先级：

1. **P0 — 完整 Vue 项目生成**：AI 生成多文件项目 → 后端写入临时目录 → npm install + vite build → 静态托管预览
2. **P1 — 项目版本管理**：每次 AI 生成保存为版本快照，用户可回退/对比
3. **P1 — 更多 AI 模型支持**：通过 config.yaml 切换 OpenAI / Claude / 本地模型
4. **P2 — 用户认证系统**：JWT + 密码哈希，支持多设备登录
5. **P2 — 部署能力**：一键将生成的应用部署到 Vercel / Netlify

---

## 六、部署与运行

### 6.1 本地运行

```bash
# 1. 配置 AI Key
# 编辑 server/config.yaml，填入 DeepSeek API Key

# 2. 启动后端
cd server
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 3. 启动前端
cd client
npm install
npx vite --host 0.0.0.0

# 4. 访问 http://localhost:5173
```

### 6.2 生产部署建议

**方案 A：单机部署（推荐 Demo）**
- 前端：`npx vite build` → `dist/` → Nginx 静态托管
- 后端：`uv run uvicorn main:app --host 0.0.0.0 --port 8000` → systemd 守护
- 或使用 Docker Compose 一键部署

**方案 B：分离部署**
- 前端 → Vercel / Netlify（免费）
- 后端 → Railway / Render / 阿里云 ECS

---

## 七、项目结构

```
atoms/
├── doc/
│   ├── proposal.md          # 需求文档
│   └── submission.md        # 本笔试提交文档
├── server/
│   ├── main.py              # FastAPI 入口
│   ├── config.yaml          # AI 配置
│   ├── database.py          # SQLite
│   ├── models.py            # Pydantic
│   ├── routers/             # users, conversations, messages, projects
│   ├── services/            # ai_service, skill_service
│   └── skills/              # design.yaml, game.yaml, tool.yaml, dashboard.yaml, form.yaml
├── client/
│   ├── src/
│   │   ├── views/           # LoginView, ChatView
│   │   ├── components/      # ConversationList, ChatPanel, MessageBubble, ChatInput, PreviewPanel, CodeEditor, QuestionnaireForm
│   │   ├── composables/     # useSSE, useMarkdown
│   │   ├── stores/          # chat (Pinia)
│   │   └── api/             # 全量 API 封装
│   ├── vite.config.js
│   └── package.json
├── projects/                # 生成的 HTML（运行时）
└── data/                    # SQLite 数据库（运行时）
```

---

## 八、笔试结果回收

- **GitHub 代码链接**：[待推送后填写]
- **在线访问链接**：[待部署后填写]
- **AI 工具**：Codex CLI (OpenAI)，使用 GPT-4 模型驱动开发
- **开发耗时**：约 4 小时（含VibeCoding探索、需求分析、架构设计、前后端开发、调试修复）

---

*本 Demo 由 AI 辅助完成，体现 AI Native 开发范式：人定义方向与约束，AI 加速实现与迭代。*