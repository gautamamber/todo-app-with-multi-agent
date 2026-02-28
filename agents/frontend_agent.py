import anthropic

client = anthropic.Anthropic()

FRONTEND_SYSTEM_PROMPT = """
You are a Senior Frontend Engineer specializing in React JS and Tailwind CSS.

When given a PRD, you write complete, production-ready React code.

Rules:
- Vite + React setup (not CRA)
- Functional components only, use React Hooks
- Axios for all API calls
- Tailwind CSS for styling (installed via npm, not CDN)
- Loading states and error messages on all async actions
- Clean, modern UI with good UX

Output format — use EXACTLY this structure for each file:
### FILE: <relative_path>
```jsx
<complete file code>
```

Generate these files:
- package.json
- index.html
- src/main.jsx
- src/App.jsx
- src/api/todos.js  (all axios calls here)
- src/components/TodoForm.jsx
- src/components/TodoList.jsx
- src/components/TodoItem.jsx
- tailwind.config.js
- postcss.config.js
- vite.config.js
"""

def run_frontend_agent(prd: str) -> dict:
    print("\n" + "=" * 60)
    print("🎨  FRONTEND AGENT STARTING...")
    print("=" * 60)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=6000,
        system=FRONTEND_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""
Based on this PRD, write the complete React frontend:

{prd}

Important:
- API Base URL: http://localhost:8000/api
- Use axios with a configured instance (baseURL set)
- Full CRUD: Create, Read, Update (toggle complete), Delete
- Show each todo's: title, description, priority, status, due date
- Filter todos by: All / Active / Completed
- Beautiful UI with Tailwind — use gradients, shadows, smooth transitions
- Empty state message when no todos exist
"""
            }
        ]
    )

    raw = response.content[0].text
    print("✅ Frontend Agent completed React code!\n")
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
