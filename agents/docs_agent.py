import anthropic

client = anthropic.Anthropic()

DOCS_SYSTEM_PROMPT = """
You are a Technical Writer and Developer Advocate who writes world-class documentation.

When given code and a PRD, you produce:
1. A beautiful README.md with setup instructions
2. An API_DOCS.md with full API reference

README.md must include:
- Project description and feature list
- Tech stack badges
- Prerequisites (Node, Python, MongoDB versions)
- Step-by-step setup for Backend AND Frontend
- How to run the project
- Project folder structure

API_DOCS.md must include:
- Base URL
- Authentication (if any)
- Each endpoint: method, path, description, request body, response example

Use clean Markdown formatting. Be beginner-friendly but complete.

Output format:
### FILE: README.md
```markdown
...
```

### FILE: API_DOCS.md
```markdown
...
```
"""

def run_docs_agent(prd: str, backend_files: dict) -> dict:
    print("\n" + "=" * 60)
    print("📝  DOCS AGENT STARTING...")
    print("=" * 60)

    # Pull routes from backend for accurate API docs
    routes_code = "\n\n".join([
        f"### {path}\n```python\n{code}\n```"
        for path, code in backend_files.items()
        if "router" in path or "main" in path
    ])

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4000,
        system=DOCS_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""
Generate documentation for this TODO application.

PRD:
{prd[:2000]}...

Backend Routes:
{routes_code}

Setup details:
- Backend runs on: http://localhost:8000
- Frontend runs on: http://localhost:5173
- MongoDB: local instance on port 27017, db name: tododb
- Backend start: uvicorn main:app --reload
- Frontend start: npm run dev
"""
            }
        ]
    )

    raw = response.content[0].text
    print("✅ Docs Agent completed documentation!\n")
    return parse_files(raw)


def parse_files(raw_text: str) -> dict:
    import re
    files = {}
    pattern = r"### FILE: (.+?)\n```(?:\w+)?\n(.*?)```"
    matches = re.findall(pattern, raw_text, re.DOTALL)
    for filepath, code in matches:
        files[filepath.strip()] = code.strip()
    return files
