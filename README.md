# Atoms Demo

AI-driven web app generation platform. Describe your idea in natural language — AI clarifies requirements, then generates a runnable Vue 3 application with live preview.

![screenshot]()

## Features

- **AI Conversation** — SSE streaming chat with Markdown rendering (200ms debounce)
- **Interactive Requirements Clarification** — AI asks structured questions before generating code, not blind generation
- **Live Preview** — Generated apps render instantly via iframe `srcdoc`, zero network latency
- **Code Editor** — Monaco Editor for viewing and editing generated code
- **Skill System** — `/design` `/game` `/tool` `/dashboard` `/form` modes inspired by Claude Code
- **Data Persistence** — SQLite stores users, conversations, messages, and projects
- **Session Isolation** — Unique username login with per-user conversation separation

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | Vue 3 + Vite + Naive UI |
| State | Pinia |
| Editor | Monaco Editor |
| Markdown | marked + highlight.js |
| Backend | Python + FastAPI |
| AI | DeepSeek (OpenAI-compatible) |
| Database | SQLite (WAL mode) |
| Fonts | DM Sans + DM Mono |

## Quick Start

### Prerequisites

- Python 3.11+ with [uv](https://docs.astral.sh/uv/)
- Node.js 18+

### 1. Configure AI

Edit `server/config.yaml`:

```yaml
ai:
  base_url: "https://api.deepseek.com/v1"
  api_key: "sk-your-api-key-here"
  model: "deepseek-chat"
```

### 2. Start Backend

```bash
cd server
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Start Frontend

```bash
cd client
npm install
npx vite --host 0.0.0.0
```

Open `http://localhost:5173`, enter a username, and start building.

## Usage

1. Enter a unique username to log in (no password required for demo)
2. Type a vague idea like "make me a todo app"
3. AI asks clarifying questions via interactive forms
4. After confirming, AI generates a single-file HTML app
5. Preview appears instantly in the right panel
6. Switch to the **Code** tab to view/edit with Monaco Editor
7. Use `/design`, `/game`, `/tool`, `/dashboard`, `/form` to activate skill modes

## Project Structure

```
atoms/
├── server/                  # Python backend
│   ├── main.py              # FastAPI entry point
│   ├── config.yaml          # AI configuration
│   ├── database.py          # SQLite initialization
│   ├── models.py            # Pydantic models
│   ├── routers/             # users, conversations, messages, projects
│   ├── services/            # ai_service, skill_service
│   └── skills/              # 5 built-in skill definitions
├── client/                  # Vue 3 frontend
│   └── src/
│       ├── views/           # LoginView, ChatView
│       ├── components/      # ChatPanel, PreviewPanel, MessageBubble, etc.
│       ├── composables/     # useSSE, useMarkdown
│       ├── stores/          # chat (Pinia)
│       └── api/             # API client
├── doc/                     # Documentation
│   ├── proposal.md
│   └── submission.md
├── projects/                # Generated HTML files (runtime)
└── data/                    # SQLite database (runtime)
```

## Deployment

### Frontend

```bash
cd client
npm run build   # outputs to dist/
```

Deploy `dist/` to Vercel, Netlify, or any static host. Update `vite.config.js` proxy target to your deployed backend URL.

### Backend

```bash
cd server
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

Deploy to Railway, Render, or any Python-compatible cloud. Ensure `data/` and `projects/` directories are writable.

## License

MIT