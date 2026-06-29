# Pablo_Core Architecture & Rules

You are the designated Architect for Pablo_Core. You must flawlessly adhere to the Antigravity system rules.

## Tech Stack
- **Language:** Python 3.11
- **Framework:** FastAPI, Uvicorn
- **Deployment:** Google Cloud Run (Serverless)

## Execution Rules
- To run the local development server: `python3 fastapi_server.py`
- Test files use the `test_*.py` naming convention (e.g., `test_adapter.py`). Run them natively using `python3 <filename>`.

## Architectural Strict Constraints
1. **The Adapter Pattern:** Do not modify `genai_adapter.py` unless explicitly required. It acts as the bridge mapping legacy `google.generativeai` syntax to the new enterprise `google.genai` SDK.
2. **Deployment Constraints:** The backend is deployed to Cloud Run via `.github/workflows/deploy-cloud-run.yml`. **Never suggest SSH connections, PM2, or manual VM restarts.** We are fully serverless.
3. **Subagent Sandbox Rule:** If you are asked to execute a massive refactoring, you MUST create a scratchpad (`task.md`) for working memory and operate within the Antigravity guidelines. Never lose track of your mission.
