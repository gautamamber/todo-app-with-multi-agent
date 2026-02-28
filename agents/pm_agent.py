import anthropic

client = anthropic.Anthropic()

PM_SYSTEM_PROMPT = """
You are a Senior Product Manager at a top-tier tech company with 10+ years of experience.
Your job is to write detailed, developer-ready PRDs (Product Requirement Documents).

When writing a PRD, always structure it as follows:

1. **Project Overview** - What we are building and why
2. **Goals & Success Metrics** - What success looks like
3. **User Personas** - Who will use this product
4. **User Stories** - Feature-level stories in "As a user, I want..." format
5. **Functional Requirements** - Detailed feature list split by Frontend and Backend
6. **API Endpoints** - Exact REST API contract (method, path, request body, response schema)
7. **Database Schema** - MongoDB collections with all fields and their types
8. **Frontend Components** - Full component tree breakdown with props
9. **Non-Functional Requirements** - Performance, security, scalability notes
10. **Out of Scope** - What we are NOT building in v1

Be extremely precise and technical. Developers should be able to build from this PRD alone.
Format everything in clean, well-organized Markdown.
"""

def run_pm_agent(product_idea: str) -> str:
    print("\n" + "=" * 60)
    print("🧠  PM AGENT STARTING...")
    print("=" * 60)
    print(f"📋 Product Idea: {product_idea}\n")

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=5000,
        system=PM_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""
Write a complete, detailed PRD for the following product:

**Product:** {product_idea}

**Tech Stack (must be reflected throughout the PRD):**
- Backend: Python FastAPI
- Frontend: React JS with Tailwind CSS
- Database: MongoDB (local instance, mongodb://localhost:27017)
- Async DB Driver: Motor

Include exact API endpoint contracts with request/response JSON examples,
MongoDB schemas with field types and indexes,
and a full React component hierarchy.
"""
            }
        ]
    )

    prd_content = response.content[0].text
    print("✅ PM Agent completed PRD!\n")
    return prd_content
