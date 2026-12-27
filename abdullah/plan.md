# My plan: uv in HavaSor

Everything here is a proposal, and the team decides. The reasons are in [research/uv-fit.md](research/uv-fit.md).

## Direction
I keep one shared Python setup for the team. A member runs one command and has the same versions as everyone else. uv is not a part the user of HavaSor sees; it is how we install and start the parts.

```
pyproject.toml (what we ask for) -> uv.lock (exact versions) -> uv sync -> the same packages on every computer
```

The core (Streamlit, Gemini, `requests`) is installed by default. Each Python add-on is a separate group, so a problem in an add-on cannot stop the core. The first version is in [setup/](setup/README.md).

## Tasks
Status on 27 December 2026.

| # | Task and result | By | Status | Waits on |
|---|---|---|---|---|
| 1 | Fit file and this plan | 27 Dec | `done`: [fit file](research/uv-fit.md) | none |
| 2 | Shared setup with the versions my teammates named | 27 Dec | `done`: [setup/](setup/README.md) | none |
| 3 | A check each member can run | 27 Dec | `done`: [check.py](setup/check.py) | none |
| 4 | Install it on my own computer and be able to explain every file | 28 Dec | `todo` | none |
| 5 | At least one Windows and one Mac teammate install it and send me the output of the check | 29 Dec | `todo` | the team |
| 6 | Confirm the versions with the owners of LangGraph, ChromaDB and Gemini | 29 Dec | `todo` | Azra, Vural, Zehra |
| 7 | The joined prototype runs from the shared setup | 1 Jan | `todo` | Tuğba, Kudret, Zehra, Alparslan |
| 8 | No version changes after this day, unless something is broken | 1 Jan | `todo` | task 7 |
| 9 | "How to install" text for the prototype proposal | 2 Jan | `todo` | task 7 |
| 10 | Weekly sprint report (my shared duty): learned, tried and failed, decisions with reasons, new learning needs | 2 Jan | `todo` | notes from every member |

## What I need and what I give
The versions come from the plans and demos in this repository. The lines about LangGraph, ChromaDB and Gemini are my assumptions.

| Teammate | I need | I give |
|---|---|---|
| Streamlit (Kudret) | nothing more: `streamlit==1.69.0`, `requests` | both, in the core |
| Gemini (Zehra) | her notebook installs the newest `google-genai`; is 3.12.0 fine? | `google-genai==3.12.0`, in the core |
| MCP (Alparslan) | nothing more: `mcp==2.4.1` | group `mcp` |
| FastAPI (Tuğba) | is 0.168.4, the version in her notes, still the one she wants? | group `fastapi`, with `uvicorn` to run it |
| DuckDB (İbrahim) | is 2.0.1 fine? It is the version in Tuğba's notes | group `duckdb` |
| LangGraph (Azra) | the version she uses, and the package that connects it to Gemini, if any | group `langgraph`, now 1.3.6 |
| ChromaDB (Vural) | the version he uses | group `chromadb`, now 1.5.9 |
| Node-RED (Abdurrahim) | nothing: it is not a Python package | nothing |
| ARTEX (Emirhan) | nothing: it is not installed | the exact list of our packages, for the security check |

## Open questions for the team
- Should the shared setup move from my folder to the main folder of the repository when the prototype is joined? Then the commands get shorter.
- Does anyone use an older Mac with an Intel processor?

## Changes
- 2026-12-27: First version.
