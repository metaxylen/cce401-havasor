# My plan: ARTEX Security Check & Risk Assessment in HavaSor

Everything here is a proposal, and the team decides. The reasoning behind not installing ARTEX and how security testing fits HavaSor is in [research/artex-fit.md](research/artex-fit.md).

## Direction
ARTEX is an offensive AI platform that automates intrusion steps; the FBI has warned that criminals and state actors use it. We do not install or run ARTEX. Instead, my role is defensive:

1. Review the team's code for secret leaks, missing input validation, and unsafe rendering.
2. Test HavaSor's components against adversarial and out-of-scope inputs (prompt injection, API key extraction attempts, personal health advice, cities/dates without data, oversized inputs, XSS payloads).
3. Deliver the team's **Package A: Technical and Ethical Risk Assessment** ([risk-assessment.md](risk-assessment.md)) by 2 January 2027.

This is an add-on and shared duty, so it never blocks the core MVP (Streamlit + Gemini + data step).

## Tasks
Status on 27 December 2026.

| # | Task and result | By | Status | Waits on |
|---|---|---|---|---|
| 1 | Research: what ARTEX is and how defensive security testing fits HavaSor | 27 Dec | `done`: [research/artex-fit.md](research/artex-fit.md) | none |
| 2 | Static secret scan and code security review across current team demos (`alparslan`, `kudret`, `tugba`, `zehra`) | 27 Dec | `done`: [research/security-check.md](research/security-check.md) | none |
| 3 | Run local adversarial and boundary tests on existing demos (`ask.py`, `main.py`, `backend.py`) | 27 Dec | `done`: 26/26 executed via [run_security_tests.py](run_security_tests.py) | none |
| 4 | Draft Package A: Technical and Ethical Risk Assessment | 2 Jan | `done` (first complete draft): [risk-assessment.md](risk-assessment.md) | none |
| 5 | Run live prompt-injection, health-advice, and hallucination checks on the integrated MVP (with live Gemini API) | 2 Jan | `todo`: test cases ready in [research/security-check.md](research/security-check.md) | Core MVP integration (1 Jan: Kudret, Zehra, Alparslan, Tuğba) |
| 6 | Update risk assessment with live MVP test results and share final Package A on MS Teams | 2 Jan | `todo` | Task 5 |

## What I need and what I give

| Teammate | I need | I give |
|---|---|---|
| Zehra (Gemini) | Final `system_instruction` and JSON schema once connected to MVP | Prompt-injection, health-refusal, and schema-validation test cases + findings on `HavaSor_Test.ipynb` |
| Kudret (Streamlit) | Integrated MVP screen to test end-to-end | UI rendering / XSS / markdown-injection check |
| Tuğba (FastAPI) | `/ask` endpoint once connected to the assistant | Endpoint boundary test results + rate-limiting recommendation |
| Alparslan (MCP / Data) | Read-only data functions and city/date bounds (`2025-12-01` – `2026-11-30`, 81 provinces) | Adversarial input test results on `ask.py` and `server.py` |
| Abdullah (`uv`, backup pair) | Shared Python environment to reproduce tests cleanly | Reproducible test script [run_security_tests.py](run_security_tests.py) |

## Open questions for the team
- Will the core MVP call Gemini with a strict `response_schema` (Pydantic/JSON schema) and validate returned city/date values in Python before calling the data step?
- Should `POST /ask` in FastAPI add a simple rate limit (e.g., per-minute request cap) to protect the free Gemini API quota?

## Changes
- 2026-12-27: Initial plan created. Completed static code review, 26 local adversarial/boundary tests across `alparslan/demo`, `tugba/demo`, and `kudret/kudret/demo`, and first complete draft of Package A risk assessment. Live Gemini testing remains scheduled for after the 1 January MVP integration.
