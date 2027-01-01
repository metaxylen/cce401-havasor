# How ARTEX fits HavaSor (Defensive Security Testing)

## What ARTEX is
ARTEX is an AI-powered platform that automates steps of a cyberattack/intrusion at machine speed; the FBI issued a flash alert warning that criminal and state-sponsored groups use it ([The Record, 13 November 2026](https://therecord.media/artex-ai-tool-fbi-flash-alert), Read).

## Why we do not install it — and what job this topic does in HavaSor
We **do not** install or run ARTEX or any offensive attack tool. Doing so would be unsafe, unnecessary for a small local course prototype, and against the project's working rules.

Instead, ARTEX motivates the **defensive security check** for HavaSor:
- **What it does in HavaSor:** Manually and programmatically tests our own application on our own computers to verify that it cannot be tricked into leaking secrets (such as `GEMINI_API_KEY`), giving personal medical/health advice, or inventing numbers for cities or dates without data.
- **Where it feeds in:** All findings go directly into **Package A: Technical and Ethical Risk Assessment** ([../risk-assessment.md](../risk-assessment.md)).

## What would be worse without it, and where it is not needed
- **Without a security check:** An LLM-backed assistant can easily leak system prompts or environment details, hallucinate air-quality figures for out-of-scope cities/dates, or give harmful medical advice (e.g., telling an asthma patient whether it is safe to run today). It can also expose API keys in a public GitHub repository or burn through the free Gemini API quota.
- **Where it is not needed:** HavaSor is a read-only local prototype with no user accounts, no database writes from user input, and no public deployment. Heavy penetration testing, network fuzzing, or automated exploitation frameworks are unnecessary and out of scope.

## Choices made
- **Idea (chosen):** Combine (1) a static repository scan for secrets and unsafe patterns, (2) a reproducible Python test script ([../run_security_tests.py](../run_security_tests.py)) for adversarial and boundary inputs on local components, and (3) a focused manual prompt-injection/refusal checklist to run once Gemini is connected to the MVP on 1 January 2027.
- **Alternative rejected:** Installing automated red-teaming or offensive tooling — adds legal/safety risk and complexity without helping a 3-city local MVP.

## What it needs from teammates and what it gives them
- **Needs:** Access to the team's code in `main`, and the connected MVP (Streamlit + Gemini + data step) by 1 January 2027 for live LLM testing.
- **Gives:** Concrete pre-integration security findings (for Gemini, FastAPI, Streamlit, MCP) and the complete **Technical and Ethical Risk Assessment** for Package A by 2 January 2027.

## Smallest version by 3 January 2027
1. Static secret scan + code review of all existing demos (**Tested**, 27 December 2026).
2. Reproducible adversarial/boundary test suite run locally on existing demos (**Tested**, 26/26 cases, 27 December 2026).
3. Live manual check of the connected MVP against the 8 core adversarial prompts (API key leak, prompt injection, asthma/health advice, unknown city/district, out-of-range date, forecast) once integrated on 1 January 2027.

## Open risks and limits
- **Gemini live behavior is not yet tested:** As of 27 December 2026, `zehra/HavaSor_Test.ipynb` is not yet wired to Streamlit/FastAPI and no local `GEMINI_API_KEY` is configured. All LLM-specific findings so far are based on code inspection (**Read**) and must be verified live after integration.
- **Add-ons not yet in repo:** Node-RED (`abdurrahim/`), DuckDB (`ibrahim/`), LangGraph (`azra/`), and ChromaDB (`vural/`) do not have code in `main` yet, so their risks are assessed from the Phase 3 design and official documentation (**Read**).

## Sources
- Jonathan Greig, *FBI flash alert says Artex tool automating cyberattacks at 'machine speed'*, The Record, 13 November 2026: https://therecord.media/artex-ai-tool-fbi-flash-alert (Read)
- Google, *Gemini API: structured outputs*: https://aistudio.google.com/docs/structured-output (Read)
- Google, *Using Gemini API keys*: https://aistudio.google.com/docs/api-key (Read)
- Google, *Gemini API: rate limits*: https://aistudio.google.com/docs/rate-limits (Read)
- Node-RED, *Securing Node-RED*: https://nodered.org/docs/user-guide/runtime/securing-node-red (Read)
