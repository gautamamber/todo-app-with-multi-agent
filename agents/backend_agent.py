import anthropic

client = anthropic.Anthropic()

BACKEND_SYSTEM_PROMPT = """
You are a Senior Backend Engineer specializing in Python FastAPI and MongoDB.

When given a PRD, you write complete, production-ready backend code.

Rules:
- Use Motor (async MongoDB driver) for all DB operations
- Use Pydantic v2 models for request/response validation
- Use PyObjectId to handle MongoDB _id serialization
- Enable CORS for http://localhost:5173
- Proper HTTP status codes and error handling
- Async/await throughout

Output format — use EXACTLY this structure for each file:
### FILE: <relative_path>
```python
<complete file code>
```

Generate these files:
- requirements.txt
- main.py
- database.py
- models.py
- routers/todos.py
"""

def run_backend_agent(prd: str) -> dict:
    print("\n" + "=" * 60)
    print("⚙️   BACKEND AGENT STARTING...")
    print("=" * 60)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=6000,
        system=BACKEND_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""
Based on this PRD, write the complete FastAPI backend:

{prd}

Important:
- MongoDB URI: mongodb://localhost:27017
- Database name: tododb
- Collection name: todos
- CORS origin: http://localhost:5173
- All routes under /api prefix
- Include a health check route GET /health
- requirements.txt must include: fastapi, uvicorn, motor, pydantic, python-dotenv
"""
            }
        ]
    )

    raw = response.content[0].text
    print("✅ Backend Agent completed FastAPI code!\n")
    return parse_files(raw)


def parse_files(raw_text: str) -> dict:
    """Parse ### FILE: blocks from agent output into a dict of {filepath: code}"""
    import re
    files = {}
    pattern = r"### FILE: (.+?)\n```(?:\w+)?\n(.*?)```"
    matches = re.findall(pattern, raw_text, re.DOTALL)
    for filepath, code in matches:
        files[filepath.strip()] = code.strip()
    return files
