# Atoms Demo

AI 驱动的网页应用生成平台。用自然语言描述你的想法 — AI 会先澄清需求，再生成可运行的 Vue 3 应用，并支持实时预览。

## 功能特性

- **AI 对话** — SSE 流式响应，Markdown 渲染（200ms 防抖）
- **交互式需求澄清** — AI 不会盲目生成，而是通过结构化问卷确认需求细节
- **实时预览** — 生成的应用通过 iframe `srcdoc` 即时渲染，零网络延迟
- **代码编辑** — Monaco Editor 支持查看和编辑生成代码
- **Skill 系统** — 受 Claude Code 启发，支持 `/design` `/game` `/tool` `/dashboard` `/form` 五种模式
- **数据持久化** — SQLite 存储用户、会话、消息、项目
- **会话隔离** — 唯一用户名登录，不同用户数据互不可见

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Naive UI |
| 状态管理 | Pinia |
| 代码编辑器 | Monaco Editor |
| Markdown | marked + highlight.js |
| 后端 | Python + FastAPI |
| AI | DeepSeek（兼容 OpenAI 接口） |
| 数据库 | SQLite（WAL 模式） |
| 字体 | DM Sans + DM Mono |

## 快速开始

### 环境要求

- Python 3.11+ 及 [uv](https://docs.astral.sh/uv/)
- Node.js 18+

### 1. 配置 AI

编辑 `server/config.yaml`：

```yaml
ai:
  base_url: "https://api.deepseek.com/v1"
  api_key: "sk-你的-api-key"
  model: "deepseek-chat"
```

### 2. 启动后端

```bash
cd server
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. 启动前端

```bash
cd client
npm install
npx vite --host 0.0.0.0
```

浏览器打开 `http://localhost:5173`，输入用户名即可开始使用。

## 使用指南

1. 输入一个唯一用户名登录（Demo 阶段无需密码）
2. 输入一个模糊需求，如"帮我做一个待办事项"
3. AI 会通过交互式表单提问，确认需求细节
4. 需求确认后，AI 生成单文件 HTML 应用
5. 右侧面板即时显示预览效果
6. 切换到 **代码** 标签页可用 Monaco Editor 查看和编辑代码
7. 使用 `/design`、`/game`、`/tool`、`/dashboard`、`/form` 切换 Skill 模式

## 项目结构

```
atoms/
├── server/                  # Python 后端
│   ├── main.py              # FastAPI 入口
│   ├── config.yaml          # AI 配置文件
│   ├── database.py          # SQLite 初始化
│   ├── models.py            # Pydantic 数据模型
│   ├── routers/             # users, conversations, messages, projects
│   ├── services/            # ai_service, skill_service
│   └── skills/              # 5 个内置 Skill 定义
├── client/                  # Vue 3 前端
│   └── src/
│       ├── views/           # LoginView, ChatView
│       ├── components/      # ChatPanel, PreviewPanel, MessageBubble 等
│       ├── composables/     # useSSE, useMarkdown
│       ├── stores/          # chat (Pinia)
│       └── api/             # API 封装
├── doc/                     # 文档
├── projects/                # 生成的 HTML 文件（运行时）
└── data/                    # SQLite 数据库（运行时）
```

## 部署

### 前端

```bash
cd client
npm run build   # 输出至 dist/
```

将 `dist/` 部署至 Vercel、Netlify 或其他静态托管平台。需将 `vite.config.js` 中的 proxy 目标地址改为已部署的后端地址。

### 后端

```bash
cd server
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

部署至 Railway、Render 或任意支持 Python 的云平台。确保 `data/` 和 `projects/` 目录可写。

## License

MIT