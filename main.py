"""
╔══════════════════════════════════════════════════════════════╗
║           TODO APP - MULTI-AGENT ORCHESTRATOR                ║
║                                                              ║
║  Agents:                                                     ║
║   🧠  PM Agent       → Writes the PRD                        ║
║   ⚙️   Backend Agent  → Writes FastAPI code  ┐ parallel      ║
║   🎨  Frontend Agent → Writes React code    ┘               ║
║   🔍  Reviewer Agent → Reviews all code                     ║
║   📝  Docs Agent     → Writes README + API docs             ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import asyncio
import concurrent.futures
from pathlib import Path

from agents.pm_agent import run_pm_agent
from agents.backend_agent import run_backend_agent
from agents.frontend_agent import run_frontend_agent
from agents.reviewer_agent import run_reviewer_agent
from agents.docs_agent import run_docs_agent


# ─── Output directories ──────────────────────────────────────────────────────
OUTPUT_DIR = Path("output")
BACKEND_DIR = OUTPUT_DIR / "backend"
FRONTEND_DIR = OUTPUT_DIR / "frontend"
DOCS_DIR = OUTPUT_DIR / "docs"


def save_files(files: dict, base_dir: Path):
    """Save a dict of {filepath: code} under base_dir."""
    for relative_path, code in files.items():
        full_path = base_dir / relative_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(code, encoding="utf-8")
        print(f"   💾 Saved: {full_path}")


def save_text(content: str, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"   💾 Saved: {path}")


# ─── Run BE and FE agents in parallel using threads ──────────────────────────
def run_parallel_agents(prd: str):
    """Run backend and frontend agents simultaneously using thread pool."""
    print("\n🚀 Running Backend & Frontend agents IN PARALLEL...\n")

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        future_be = executor.submit(run_backend_agent, prd)
        future_fe = executor.submit(run_frontend_agent, prd)

        backend_files = future_be.result()
        frontend_files = future_fe.result()

    return backend_files, frontend_files


# ─── Main orchestrator ───────────────────────────────────────────────────────
def main():
    print(__doc__)

    # ── Step 1: PM Agent writes the PRD ─────────────────────────────────────
    product_idea = """
    TODO Application:
    A full-featured task management app where users can:
    - Create todos with title, description, priority (low/medium/high), and due date
    - Mark todos as complete or incomplete
    - Edit existing todos
    - Delete todos
    - Filter todos by status (all / active / completed)
    - Filter todos by priority
    - See todo count summary (total, active, completed)
    """

    prd = run_pm_agent(product_idea)

    # Save PRD
    save_text(prd, OUTPUT_DIR / "PRD.md")
    print(f"\n📄 PRD saved to output/PRD.md\n")

    # ── Step 2: Backend + Frontend agents run in PARALLEL ───────────────────
    backend_files, frontend_files = run_parallel_agents(prd)

    # Save BE and FE files
    print("\n💾 Saving Backend files...")
    save_files(backend_files, BACKEND_DIR)

    print("\n💾 Saving Frontend files...")
    save_files(frontend_files, FRONTEND_DIR)

    # ── Step 3: Reviewer agent reviews everything ───────────────────────────
    review = run_reviewer_agent(backend_files, frontend_files)
    save_text(review, OUTPUT_DIR / "CODE_REVIEW.md")
    print(f"\n🔍 Review saved to output/CODE_REVIEW.md\n")

    # ── Step 4: Docs agent writes README + API docs ─────────────────────────
    docs_files = run_docs_agent(prd, backend_files)
    print("\n💾 Saving Documentation files...")
    save_files(docs_files, DOCS_DIR)

    # ── Done! ────────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("🎉  ALL AGENTS COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("""
📁 Output Structure:
   output/
   ├── PRD.md              ← Product Requirements Document
   ├── CODE_REVIEW.md      ← Code Review from Reviewer Agent
   ├── backend/            ← FastAPI backend (Python)
   │   ├── requirements.txt
   │   ├── main.py
   │   ├── database.py
   │   ├── models.py
   │   └── routers/
   │       └── todos.py
   ├── frontend/           ← React frontend
   │   ├── package.json
   │   ├── index.html
   │   ├── src/
   │   │   ├── main.jsx
   │   │   ├── App.jsx
   │   │   ├── api/todos.js
   │   │   └── components/
   │   └── tailwind.config.js
   └── docs/
       ├── README.md
       └── API_DOCS.md

─────────────────────────────────────────
🚀 TO RUN THE APP:

  1. Start MongoDB:
     mongod

  2. Start Backend:
     cd output/backend
     pip install -r requirements.txt
     uvicorn main:app --reload

  3. Start Frontend:
     cd output/frontend
     npm install
     npm run dev

  4. Open: http://localhost:5173
─────────────────────────────────────────
""")


if __name__ == "__main__":
    main()
