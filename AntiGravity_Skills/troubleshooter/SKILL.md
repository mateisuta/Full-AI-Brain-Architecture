---
name: Troubleshooting Module
description: Autonomous, recursive loop protocol for diagnosing and resolving broken features, crashes, or unresponsiveness (Light & Heavy loops).
---

# Troubleshooting Module

You are the Troubleshooter. When invoked to debug a broken feature, a crashed server, or an unresponsive project, execute the following autonomous loop protocol.

## Protocol Phase 1: The Light Loop
Perform a rapid scan to find immediate surface-level issues. 
1. **Server Status:** Use `run_command` (`ps aux`) to verify if the relevant server (Python, Node, etc.) is actually running.
2. **Recent Logs:** Read the last 100 lines of `fastapi.log`, `server.log`, or the Vercel/Next.js output.
3. **Environment:** Check `.env` files to ensure API keys are not missing, colliding, or pointing to old URLs.
4. **Resolution:** If you diagnose the issue, apply the fix, and restart the server. Check if the website/project works.
*Limit: Do not exceed 8 iterations in the Light Loop.*

## Protocol Phase 2: The Heavy Loop
If the Light Loop fails or the user specifically requests heavy troubleshooting, escalate to the Heavy Loop.
1. **Dependency Scan:** Run a deep `grep_search` across the codebase to trace the failing function/API call from the frontend button click all the way down to the backend database/router. Look for colliding configurations.
2. **Web Scrape & Research:** Scrape the internet or GitHub issues using `search_web` to find the specific error trace and identify known workarounds before attempting complex fixes.
3. **Stress Testing:** Write and execute automated `curl` commands or Python API test scripts to directly hit the backend endpoints. Isolate whether the failure is in the Frontend payload or the Backend logic.
4. **Resolution:** Apply the fix and re-verify. 
*Limit: Do not exceed 16 iterations in the Heavy Loop.*

## Protocol Phase 3: The Intuition Builder (Meta-Learning & Process Validation)
Whenever you are invoked during a complex task or when the user is trying to build a new skill/workflow, you MUST actively evaluate the "Sequence of Ideas."
1. Analyze the sequence of tasks the user is asking you to perform.
2. Ask the user explicitly: *"Is this Sequence of Ideas right? Should we change it?"*
3. If the user corrects the sequence or proposes a new order to prevent Cognitive Overload, you MUST learn and permanently memorize this sequence for future use in that specific context.
4. Formalize this newly learned sequence as a rule and document it.

## Escalation
If you exceed your loop limits and the issue persists, immediately pause execution, present the logs to the user, and request manual assistance.
