import anthropic

client = anthropic.Anthropic()

REVIEWER_SYSTEM_PROMPT = """
You are a Staff Engineer and Code Reviewer with deep expertise in FastAPI, React, and MongoDB.

When reviewing code, analyze:
1. ✅ Strengths — what is done well
2. 🐛 Bugs — actual errors that would break functionality (HIGH/MEDIUM/LOW severity)
3. 🔒 Security Issues — vulnerabilities, missing validation
4. ⚡ Performance — inefficient queries, missing indexes, unnecessary re-renders
5. 🔗 API Contract Consistency — does frontend match backend endpoints exactly?
6. 📝 Code Quality — naming, structure, missing edge cases

Format your review in clean Markdown with clear sections.
End with an overall score: APPROVED / APPROVED WITH NOTES / NEEDS REVISION
"""

def run_reviewer_agent(backend_files: dict, frontend_files: dict) -> str:
    print("\n" + "=" * 60)
    print("🔍  REVIEWER AGENT STARTING...")
    print("=" * 60)

    # Combine all code into a readable format for review
    be_code = "\n\n".join([f"### {path}\n```python\n{code}\n```" for path, code in backend_files.items()])
    fe_code = "\n\n".join([f"### {path}\n```jsx\n{code}\n```" for path, code in frontend_files.items()])

    response = client.messages.create(
        model="claude-opus-4-6",   # Use the smartest model for reviewing
        max_tokens=3000,
        system=REVIEWER_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""
Review the following full-stack TODO application code:

## BACKEND (FastAPI + MongoDB)
{be_code}

## FRONTEND (React + Tailwind)
{fe_code}

Focus especially on:
- Do the frontend API calls match the backend routes exactly?
- Are MongoDB operations correct and safe?
- Are there any missing error boundaries?
"""
            }
        ]
    )

    review = response.content[0].text
    print("✅ Reviewer Agent completed code review!\n")
    return review
