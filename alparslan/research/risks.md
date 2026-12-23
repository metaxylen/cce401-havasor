# What can go wrong

| Risk | Example | What I would do (Idea) |
|---|---|---|
| Wrong numbers | model estimate presented as a measurement | every answer says "CAMS model estimate" and gives unit and hours used |
| Wrong numbers | wrong time zone, missing hours, month not finished | use `Europe/Istanbul`, return the date range and hour count |
| Wrong numbers | the model changes a number while writing the answer | check the 10 example answers by hand, show the table next to the text |
| Unsafe access | free SQL reads or writes files ([tests.md](tests.md)) | no SQL tool, external access off, configuration locked |
| Open server | anyone on the network calls the tools | run on localhost; add authentication before going online |
| Prompt injection | a health document contains "ignore your instructions" | only documents the team chose, return them with their source, no tool that writes or sends |
| Breaking changes | SDK or a LangChain package changes | pin versions with uv |
| Health advice | the assistant sounds like a doctor | quote the guideline and link it, no personal advice |

On injection: in my Phase 2 test, a tool result with an instruction inside arrived as a normal result. [OWASP](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) says it is unclear whether a fool-proof prevention exists. The [tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) requires servers to validate inputs, control access, rate limit and sanitize outputs (Read).
