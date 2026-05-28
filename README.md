# LangGraph AI Chatbot

A ChatGPT-style conversational chatbot built with **LangGraph** and **Google Gemini**.
It supports multi-turn conversations with **tool use** (web search + calculator) and
**persistent chat history** stored per conversation thread in SQLite — so you can leave,
come back, and resume any past conversation.

Two frontends are included: a **React (Vite)** web UI backed by a FastAPI server, and a
self-contained **Streamlit** app.

## Features

- 🧠 **LangGraph agent** — an LLM node wired to a `ToolNode` with conditional routing,
  so the model can call tools and loop back as needed.
- 🔧 **Tools** — DuckDuckGo web search and a basic calculator.
- 💾 **Persistent history** — `SqliteSaver` checkpointer keeps every thread's messages;
  threads can be listed, reopened, and deleted.
- 🌐 **FastAPI backend** — REST endpoints for chat, thread management, and history.
- ⚛️ **React frontend** — sidebar of conversations + chat window.
- 📊 **Streamlit UI** — an alternative single-file frontend with streaming responses.

## Architecture

```
                ┌──────────────────────┐
React (Vite) ──▶│  FastAPI (server.py) │──┐
                └──────────────────────┘  │
                ┌──────────────────────┐  │   ┌────────────────────────┐
Streamlit  ────▶│   chatbot.py graph   │◀─┴──▶│ LangGraph + Gemini      │
(streamlitbot)  │  (workflow + tools)  │      │ tools: search, calc     │
                └───────────┬──────────┘      └────────────────────────┘
                            ▼
                  SQLite checkpointer
                  (per-thread history)
```

## Setup

### 1. Backend

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate   |   macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create your environment file (the key is **never** committed):

```bash
# from the repo root
cp .env.example backend/.env
# then edit backend/.env and set GOOGLE_API_KEY
```

Get a free key from [Google AI Studio](https://aistudio.google.com/app/apikey).

### 2a. Run the FastAPI + React stack

```bash
# terminal 1 — API
cd backend
uvicorn server:app --reload --port 8000

# terminal 2 — web UI
cd frontend
npm install
npm run dev
```

Open the Vite dev URL (default <http://localhost:5173>). The frontend talks to the API
at `http://localhost:8000` (see `frontend/src/App.jsx`).

### 2b. Or run the Streamlit UI

```bash
cd backend
streamlit run streamlitbot.py
```

## API Endpoints (FastAPI)

| Method | Path                  | Description                          |
|--------|-----------------------|--------------------------------------|
| GET    | `/threads`            | List all conversation threads        |
| POST   | `/threads`            | Create a new thread                  |
| DELETE | `/threads/{id}`       | Delete a thread and its history      |
| GET    | `/history/{id}`       | Get messages for a thread            |
| POST   | `/chat`               | Send a message, get the AI reply     |

## Project Structure

```
.
├── backend/
│   ├── chatbot.py        # LangGraph workflow, tools, SQLite checkpointer
│   ├── server.py         # FastAPI REST API
│   ├── streamlitbot.py   # Streamlit chat UI
│   └── requirements.txt
├── frontend/             # React + Vite + Tailwind web UI
│   └── src/
├── .env.example
└── .gitignore
```

## Security

API keys are loaded from the `GOOGLE_API_KEY` environment variable via `python-dotenv`.
No keys are stored in the source. The SQLite history databases (`*.db`) are git-ignored.
