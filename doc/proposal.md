# Atoms - AI Chat 应用需求文档

## 1. 项目概述

Atoms 是一个面向非程序专业人员的 AI Chat 应用，用户通过自然语言描述需求，AI 自动生成可运行的 Vue3 前端应用（单文件 HTML），并在浏览器中实时预览效果。当前阶段为 Demo 演示版本。

### 核心流程

```
用户登录(唯一标识) → 创建会话 → 输入需求 → AI 流式生成代码 → iframe 实时预览 + 代码编辑 → 迭代修改
```

---

## 2. 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | Vue 3 + Vite | SPA 应用 |
| 前端组件库 | Naive UI | 简约白色风格组件库 |
| 代码编辑器 | Monaco Editor | 预览面板中的代码编辑功能 |
| Markdown | marked + highlight.js | AI 回复渲染 |
| 状态管理 | Pinia | Vue3 官方状态管理 |
| 后端 | Python + FastAPI | REST API + SSE 流式 |
| 数据库 | SQLite | 聊天历史 + 生成代码存储 |
| AI | DeepSeek (OpenAI 兼容接口) | 通过配置文件管理 |
| 预览 | iframe + 静态文件服务 | 实时预览生成的应用 |

---

## 3. 功能需求

### 3.1 用户模块

- 用户无需注册/密码，输入一个**唯一标识**（如昵称）作为用户名
- 后端根据用户名进行会话隔离，不同用户数据互不可见
- 首次输入即创建用户，后续相同标识自动关联历史数据

### 3.2 会话模块

- 支持创建多个会话
- 每个会话包含聊天历史和生成的代码项目
- 会话列表展示，可切换查看
- 支持重命名、删除会话

### 3.3 AI 对话模块

- 用户输入自然语言需求
- AI 以 **SSE 流式** 返回响应（Markdown + 代码块）
- 前端渲染 Markdown（代码高亮、表格、列表等）
- **防抖要求**：最低渲染频率 200ms，避免高频 DOM 更新

### 3.4 代码生成与预览

- AI 生成**单文件 HTML**（内嵌 Vue3 CDN + 所需样式/逻辑）
- 代码文件自动保存至后端文件系统
- 通过 iframe 加载静态文件服务实现实时预览
- 预览面板包含 **Tab 栏**：
  - **预览 Tab**：iframe 展示生成的应用
  - **代码 Tab**：Monaco Editor，支持编辑代码，编辑后点击刷新可更新预览
- AI 每次回复后自动更新预览内容

### 3.5 Demo 范围限定

- 单机部署，无需容器化
- 无需用户权限管理
- 无需生产级错误监控
- AI 生成的代码为纯前端应用，不含后端逻辑

---

## 4. 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                     Browser                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  会话列表     │  │  对话区域     │  │  预览面板     │   │
│  │  (Vue3)      │  │  (Markdown)  │  │  ┌─Tab─────┐ │   │
│  │              │  │              │  │  │预览│代码 │ │   │
│  └──────────────┘  └──────────────┘  │  ├─────────┤ │   │
│                                      │  │ iframe / │ │   │
│                                      │  │ Monaco  │ │   │
│                                      │  └─────────┘ │   │
│                                      └──────────────┘   │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP / SSE
┌──────────────────────▼──────────────────────────────────┐
│                 FastAPI Server                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐   │
│  │ 用户 API  │  │ 会话 API  │  │  AI Chat API (SSE)  │   │
│  └──────────┘  └──────────┘  └──────────────────────┘   │
│  ┌──────────┐  ┌──────────────────────────────────────┐ │
│  │ 项目 API  │  │  静态文件服务 (预览HTML)             │ │
│  └──────────┘  └──────────────────────────────────────┘ │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│    SQLite DB           │    config.yaml                  │
│    - users             │    - base_url                   │
│    - conversations     │    - api_key                    │
│    - messages          │    - model                      │
│    - projects          │                                 │
└───────────────────────┴─────────────────────────────────┘
```

---

## 5. 数据模型

### 5.1 users 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| username | TEXT UNIQUE | 用户唯一标识 |
| created_at | DATETIME | 创建时间 |

### 5.2 conversations 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| user_id | INTEGER FK | 所属用户 |
| title | TEXT | 会话标题（默认取第一条用户消息前20字） |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 5.3 messages 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| conversation_id | INTEGER FK | 所属会话 |
| role | TEXT | user / assistant |
| content | TEXT | 消息内容（Markdown） |
| created_at | DATETIME | 创建时间 |

### 5.4 projects 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| conversation_id | INTEGER FK | 关联会话 |
| message_id | INTEGER FK | 关联 AI 消息（该消息生成的代码） |
| html_content | TEXT | 生成的 HTML 代码 |
| status | TEXT | building / ready / error |
| created_at | DATETIME | 创建时间 |

---

## 6. API 设计

### 6.1 用户

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/users/login | 登录/注册（传入 username），返回 user_id |
| GET | /api/users/me | 获取当前用户信息（Header: X-User-Id） |

### 6.2 会话

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/conversations | 获取会话列表（Header: X-User-Id） |
| POST | /api/conversations | 创建会话 |
| PUT | /api/conversations/{id} | 更新会话（重命名） |
| DELETE | /api/conversations/{id} | 删除会话 |

### 6.3 消息

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/conversations/{id}/messages | 获取历史消息 |
| POST | /api/conversations/{id}/chat | 发送消息（SSE 流式响应） |

### 6.4 项目

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/conversations/{id}/project | 获取当前会话最新项目 |
| GET | /api/projects/{id} | 获取项目详情（含 HTML） |
| PUT | /api/projects/{id} | 更新项目 HTML（用户编辑后保存） |
| GET | /api/projects/{id}/preview | 返回 HTML 内容（用于 iframe 预览） |

### 6.5 SSE 事件格式

```
event: message
data: {"delta": "这是", "type": "text"}

event: message
data: {"delta": "```html\n<!DOCTYPE html>...", "type": "code"}

event: project
data: {"project_id": 1, "html_content": "..."}

event: done
data: {}
```

---

## 7. 前端设计

### 7.1 设计方向

- **风格**：极致简约白色（Refined Minimalism）
- **主色调**：白色 + 极淡灰背景 + 深色文字
- **字体**：使用 Geist 或 DM Sans 等现代几何无衬线字体
- **组件库**：Naive UI（天然适配简约白色风格）
- **氛围**：干净、克制、留白充足、无多余装饰

### 7.2 页面布局

```
┌──────────────────────────────────────────────────┐
│  Header (Logo + 用户名 + 退出)                    │
├──────────┬───────────────────────┬───────────────┤
│ 会话列表  │  对话区域              │  预览面板       │
│          │                       │ ┌───────────┐ │
│ + 新会话  │  ┌─────────────────┐  │ │预览│代码  │ │
│          │  │ 用户消息          │  │ ├───────────┤ │
│ 会话1    │  │ AI 回复 (Markdown)│  │ │           │ │
│ 会话2    │  │ ```html          │  │ │  iframe /  │ │
│ 会话3    │  │ <!DOCTYPE html>  │  │ │  Monaco    │ │
│          │  └─────────────────┘  │ │  Editor   │ │
│          │  ┌─────────────────┐  │ │           │ │
│          │  │ 输入框 + 发送    │  │ │           │ │
│          │  └─────────────────┘  │ └───────────┘ │
└──────────┴───────────────────────┴───────────────┘
```

### 7.3 核心组件

| 组件 | 说明 |
|------|------|
| `UserLogin` | 用户名输入登录页，极简居中布局 |
| `ConversationList` | 左侧会话列表，简洁条目 |
| `ChatView` | 中间对话区域（Markdown 渲染） |
| `MessageBubble` | 单条消息气泡（用户右对齐/AI左对齐） |
| `ChatInput` | 底部输入框，支持 Enter 发送，Shift+Enter 换行 |
| `PreviewPanel` | 右侧预览面板，Tab 切换预览/代码 |
| `CodeEditor` | Monaco Editor 封装，代码编辑模式 |

### 7.4 Markdown 渲染

- 使用 `marked` 解析 Markdown
- 使用 `highlight.js` 进行代码语法高亮
- **防抖渲染**：通过 200ms 间隔控制更新频率，流式接收过程中累积 delta 批量更新
- 支持 GFM 表格、任务列表、代码块

### 7.5 路由设计

| 路径 | 组件 | 说明 |
|------|------|------|
| `/login` | UserLogin | 登录页 |
| `/chat` | ChatLayout | 主聊天界面（默认新建会话） |
| `/chat/:conversationId` | ChatLayout | 指定会话 |

---

## 8. AI 交互流程

### System Prompt 核心指令

AI 的角色是专业前端开发者，接收用户需求后生成**单文件 HTML**：

- 输出格式：单个完整的 HTML 文件，内嵌 `<script type="importmap">` 引入 Vue3 CDN
- 技术栈：Vue3 Composition API + `<script setup>`，使用 CDN 依赖
- 约束：纯前端，所有资源通过 CDN 加载（Vue、CSS 框架等）
- 输出规范：在 Markdown 代码块 ` ```html ` 中输出完整代码
- 设计质量：生产级 UI，响应式布局，良好的交互体验

### 对话流程

```
用户发送需求
    ↓
后端构建 Prompt（系统指令 + 历史消息 + 新需求）
    ↓
调用 DeepSeek API（stream=True）
    ↓
SSE 转发到前端（delta 逐字推送）
    ↓
前端 200ms 防抖渲染 Markdown
    ↓
流结束后解析 HTML 代码块
    ↓
保存 project 到数据库
    ↓
推送 project 事件到前端
    ↓
前端自动加载 iframe 预览
```

---

## 9. 配置文件

### config.yaml（后端）

```yaml
ai:
  base_url: "https://api.deepseek.com/v1"
  api_key: "sk-your-api-key"
  model: "deepseek-chat"

server:
  host: "0.0.0.0"
  port: 8000

database:
  path: "./data/atoms.db"

projects:
  storage_path: "./projects"
```

---

## 10. 项目文件结构

```
atoms/
├── doc/
│   └── proposal.md              # 本需求文档
├── server/                      # Python 后端
│   ├── main.py                  # FastAPI 入口
│   ├── config.yaml              # 配置文件
│   ├── requirements.txt         # Python 依赖
│   ├── database.py              # SQLite 数据库操作
│   ├── models.py                # Pydantic 模型
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── users.py             # 用户路由
│   │   ├── conversations.py     # 会话路由
│   │   ├── messages.py          # 消息路由（含 SSE）
│   │   └── projects.py          # 项目路由
│   └── services/
│       ├── __init__.py
│       └── ai_service.py        # AI 调用服务
├── client/                      # Vue3 前端
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── router/
│       │   └── index.js
│       ├── views/
│       │   ├── LoginView.vue
│       │   └── ChatView.vue
│       ├── components/
│       │   ├── ConversationList.vue
│       │   ├── ChatPanel.vue
│       │   ├── MessageBubble.vue
│       │   ├── ChatInput.vue
│       │   ├── PreviewPanel.vue
│       │   └── CodeEditor.vue
│       ├── composables/
│       │   ├── useSSE.js         # SSE 流式处理（含防抖）
│       │   └── useMarkdown.js    # Markdown 渲染
│       ├── api/
│       │   └── index.js          # API 封装
│       ├── stores/
│       │   └── chat.js           # Pinia 状态管理
│       └── styles/
│           └── main.css
├── projects/                    # 生成的项目 HTML 存放目录（运行时）
└── data/                        # SQLite 数据库文件（运行时）
```
