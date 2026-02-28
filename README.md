# 🤖 TODO App — Multi-Agent Code Generator

A multi-agent system powered by Claude that automatically generates a full-stack TODO application from scratch.

## Architecture

```
main.py (Orchestrator)
    │
    ├── 🧠  PM Agent        (claude-opus-4-6)   → Writes detailed PRD
    │
    ├── ⚙️   Backend Agent   (claude-sonnet-4-6) ─┐  Run in PARALLEL
    ├── 🎨  Frontend Agent  (claude-sonnet-4-6) ─┘
    │
    ├── 🔍  Reviewer Agent  (claude-opus-4-6)   → Reviews all code
    │
    └── 📝  Docs Agent      (claude-sonnet-4-6) → Writes README + API docs
```

## What Gets Generated

| Agent | Output |
|-------|--------|
| PM Agent | `output/PRD.md` — Full Product Requirements Document |
| Backend Agent | `output/backend/` — Complete FastAPI app |
| Frontend Agent | `output/frontend/` — Complete React app |
| Reviewer Agent | `output/CODE_REVIEW.md` — Code review report |
| Docs Agent | `output/docs/` — README + API documentation |

## Setup

### 1. Clone / copy this project

```bash
cd todo-multi-agent
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Anthropic API key

```bash
cp .env.example .env
# Edit .env and add your key
export ANTHROPIC_API_KEY=your_key_here
```

Or on Windows:
```
set ANTHROPIC_API_KEY=your_key_here
```

### 4. Run the multi-agent system

```bash
python main.py
```

This will take ~2-3 minutes. You'll see each agent working in real time.

---

## Running the Generated TODO App

After `python main.py` completes:

### Start MongoDB
```bash
mongod
```

### Start Backend
```bash
cd output/backend
pip install -r requirements.txt
uvicorn main:app --reload
# Runs on http://localhost:8000
```

### Start Frontend
```bash
cd output/frontend
npm install
npm run dev
# Runs on http://localhost:5173
```

Open `http://localhost:5173` in your browser 🎉

---

## Project Structure

```
todo-multi-agent/
├── main.py                   ← Orchestrator (run this)
├── requirements.txt          ← anthropic SDK
├── .env.example              ← Copy to .env and add API key
├── agents/
│   ├── pm_agent.py           ← PM: generates PRD
│   ├── backend_agent.py      ← BE: generates FastAPI code
│   ├── frontend_agent.py     ← FE: generates React code
│   ├── reviewer_agent.py     ← Reviewer: reviews all code
│   └── docs_agent.py         ← Docs: generates README + API docs
└── output/                   ← Generated here after running
    ├── PRD.md
    ├── CODE_REVIEW.md
    ├── backend/
    ├── frontend/
    └── docs/
```

## Customizing

To build a different app, edit the `product_idea` variable in `main.py`:

```python
product_idea = """
  Your custom product description here...
  Include features, user roles, key workflows
"""
```

The agents will adapt and generate everything from scratch for your idea.
# todo-app-with-multi-agent
