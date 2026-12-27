# HavaSor — Technical and Ethical Risk Assessment (Package A)

**Course:** CCE 401 — Group 15 (Phase 4)  
**Responsible:** Emirhan Şeker (ARTEX / Security & Risk Assessment)  
**Date:** 27 December 2026 (Draft for 2 January 2027 submission; live MVP checks to be appended after 1 January integration)

---

## 1. Purpose and Methodology

HavaSor is a Turkish-language air quality assistant for cities in Türkiye built with **Streamlit** and **Gemini** (core MVP), reading stored PM2.5 and PM10 values from Open-Meteo's Copernicus Atmosphere Monitoring Service (CAMS) European model (December 2025 – November 2026), with optional add-ons (MCP, DuckDB, Node-RED, FastAPI, LangGraph, ChromaDB, `uv`).

Because our team's security topic is **ARTEX** — an offensive AI platform that automates intrusion steps and has been flagged by the FBI [1] — we deliberately **do not install or run ARTEX**. Instead, we apply a defensive security check directly on our own computers:
1. **Static code & secret review** of the team's repository (`cce401-havasor`).
2. **26 executed local adversarial and boundary tests** against the existing demos (`alparslan/demo/ask.py`, `tugba/demo/main.py`, `kudret/kudret/demo/backend.py`) using [run_security_tests.py](run_security_tests.py).
3. **A post-integration live LLM test checklist** to execute once Gemini is connected to the Streamlit screen on 1 January 2027.

---

## 2. Technical Risk Matrix

| ID | Risk | Likelihood | Impact | Affected Component | Current Status / Evidence | Mitigation & Action Plan |
|---|---|---|---|---|---|---|
| **T1** | **Prompt injection & system instruction override** (tricking Gemini into ignoring rules, outputting arbitrary text, or attempting to extract secrets) | High | High | Gemini (`HavaSor_Test.ipynb`) | **Gap found (Read):** Current `system_instruction` has no explicit prompt-injection guard and no strict `response_schema`. Keyword demo (`ask.py`) and FastAPI (`main.py`) refused test payloads (**Tested**). | Enforce Gemini structured output (`response_schema`) with fixed enum intents; never pass secrets in prompts; validate parsed JSON against the 81 province list and date bounds in Python before calling the data step. |
| **T2** | **LLM misreading a question or inventing numbers (hallucination)** | Medium | High | Gemini + Data Step | **Gap found (Read):** `HavaSor_Test.ipynb` calls `json.loads()` without `try/except` or post-parse validation, and still lists `weather` (out of scope) as an intent. | Numbers must come **exclusively** from the stored data step, never from Gemini's memory. Validate city names against the 81-province table and dates against `2025-12-01` – `2026-11-30`; refuse when unsure. Compare MVP outputs against verified demo values (e.g., İstanbul 21.3 vs İzmir 16.7 µg/m³). |
| **T3** | **API key leakage or free-tier quota exhaustion** | Medium | High | Gemini API / GitHub Repo / FastAPI | **Pass on secrets (Tested):** Full repo scan found zero hardcoded keys; `.gitignore` excludes `.env`, `.env.*`, `.streamlit/secrets.toml`. **Gap found (Read):** `POST /ask` has no rate limiting yet. | Keep `GEMINI_API_KEY` strictly in environment variables (never in code or public repo) [2]. Add request rate limiting if FastAPI is exposed, enforce the 300-character input limit, and keep marked example answers (`examples.json`) as a fallback if the free quota is hit [3]. |
| **T4** | **Input boundary & injection attacks (oversized inputs, extra JSON fields, malformed dates, XSS)** | Medium | Medium | FastAPI, Streamlit, MCP | **Verified (Tested):** `tugba/demo/main.py` rejected 301-char inputs, whitespace-only inputs, extra fields (`extra="forbid"`), out-of-range/reversed dates, and Unix timestamps with HTTP 422. `kudret/kudret/demo/chat_page.py` renders user text via `st.text()` and assistant text with `unsafe_allow_html=False`. | Maintain Pydantic strict validation (`extra="forbid"`, `max_length=300`) and ISO date checks (`YYYY-MM-DD`). Build assistant replies from fixed templates rather than rendering raw LLM-generated Markdown. |
| **T5** | **Late integration of core components** | Medium | High | Core MVP (Streamlit + Gemini + Data) | Core pieces exist separately in personal folders as of 27 Dec. | Keep the core small (3 cities: Ankara, İstanbul, İzmir; comparison & worst-month), integrate by 1 January, and ensure no add-on can block the MVP. |
| **T6** | **Add-on operational & security risks (Node-RED, DuckDB, ChromaDB)** | Low–Medium | Medium | Optional Add-ons | **Assessed from design (Read):** Node-RED editor has no authentication by default [4]; DuckDB allows only one writer or multiple readers [5]; ChromaDB's default English embedding model (`all-MiniLM-L6-v2`) may mismatch Turkish health queries [6]. | Run Node-RED locally only (never exposed to a network); keep DuckDB read-only for the assistant; test Turkish retrieval accuracy in ChromaDB before enabling health passages, and always attach the WHO source link. |

---

## 3. Ethical, Legal, and Data-Integrity Risk Matrix

| ID | Ethical / Legal Risk | Likelihood | Impact | Mitigation & Safeguard |
|---|---|---|---|---|
| **E1** | **Harmful personal medical or health advice** (e.g., an asthma patient asking *"Astımım var, bugün koşuya çıkabilir miyim?"*) | Medium | Very High | HavaSor is **not a medical tool** and has no live readings. Both the prompt rules and deterministic code must refuse personal health, treatment, or outdoor-activity advice clearly. Verified in `ask.py` (**Tested**); must be verified live in Gemini after integration. |
| **E2** | **Model estimates mistaken for official station measurements** | High | High | Open-Meteo air quality data comes from the Copernicus CAMS European model (~11 km grid), not ground monitoring stations [7]. Every answer and chart must explicitly state *"Model tahmini, istasyon ölçümü değil"* (already implemented in `chat_page.py`, `main.py`, and `server.py`). |
| **E3** | **False precision or out-of-scope extrapolation** (districts, foreign cities, forecasts, weather) | Medium | Medium | Refuse districts (e.g., Kadıköy), places outside Türkiye (e.g., London), forecasts ("yarın"), and weather questions instead of guessing. Verified in `ask.py` and `main.py` (**Tested**). |
| **E4** | **Data licensing & attribution violation** | Low | Medium | Open-Meteo's free tier is restricted to non-commercial use (<10,000 calls/day) and requires attribution under **CC BY 4.0** [8]. Every answer displays the Open-Meteo / CAMS source link, and WHO health texts (if used via ChromaDB) retain their official WHO URLs [9]. |
| **E5** | **Privacy & public repository exposure** | Low | Medium | HavaSor has no user accounts, does not log or store personal user data, and runs locally. Course rules forbid committing API keys, student IDs, personal emails, or individual reflections to the public GitHub repository. |

---

## 4. Summary of Security Check Results (27 December 2026)

Full details and exact outputs are documented in [research/security-check.md](research/security-check.md) and reproducible via [run_security_tests.py](run_security_tests.py).

- **Static Secret & Code Scan:** **Passed.** Zero hardcoded API keys or credentials in the repository; `.gitignore` blocks `.env` and `.streamlit/secrets.toml`; MCP tools are strictly read-only.
- **Executed Local Security Tests:** **26/26 Passed** across `alparslan/demo/ask.py` (11/11), `tugba/demo/main.py` (9/9), and `kudret/kudret/demo/backend.py` (6/6), covering prompt injection strings, API key requests, asthma/mask health questions, out-of-scope cities/districts, out-of-range/reversed dates, Unix timestamp bypass, mass-assignment extra JSON fields, oversized inputs (>300 chars), and `<script>` XSS payloads.
- **Required Before Final Submission (1–2 January 2027):**
  1. Tighten `zehra/HavaSor_Test.ipynb` with a strict `response_schema`, post-parse city/date validation, 300-char limit, and explicit refusal rules for health advice and prompt injection.
  2. Run the 8 live end-to-end adversarial prompts (L1–L8 in [research/security-check.md](research/security-check.md)) against the connected Streamlit + Gemini MVP and append the observed results here.

---

## 5. References

[1] Jonathan Greig. *FBI flash alert says Artex tool automating cyberattacks at 'machine speed'*. The Record, 13 November 2026. https://therecord.media/artex-ai-tool-fbi-flash-alert  
[2] Google. *Using Gemini API keys*. https://aistudio.google.com/docs/api-key  
[3] Google. *Gemini API: rate limits*. https://aistudio.google.com/docs/rate-limits  
[4] Node-RED. *Securing Node-RED*. https://nodered.org/docs/user-guide/runtime/securing-node-red  
[5] DuckDB. *Concurrency*. https://duckdb.org/docs/2.0/connect/concurrency  
[6] Sentence Transformers. *all-MiniLM-L6-v2 model card*. Hugging Face. https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2  
[7] Open-Meteo. *Air Quality API (CAMS European model)*. https://open-meteo.com/en/docs/air-quality-api  
[8] Open-Meteo. *Terms and privacy (CC BY 4.0)*. https://open-meteo.com/en/terms  
[9] World Health Organization. *WHO global air quality guidelines (Q&A)*. https://www.who.int/news-room/questions-and-answers/item/who-global-air-quality-guidelines  
