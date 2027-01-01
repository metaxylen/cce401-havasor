# The shared setup

One list of packages for the whole team. `uv.lock` holds the exact versions, so everyone gets the same ones.

## 1. Install uv (once)

| Computer | Command |
|---|---|
| Windows (PowerShell) | `winget install --id=astral-sh.uv -e` |
| Mac with Homebrew | `brew install uv` |
| Mac or Linux without Homebrew | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

Close the terminal, open it again and type `uv --version`. A version number means it worked. Other ways are in the [uv documentation](https://docs.astral.sh/uv/getting-started/installation/).

You do not have to install Python yourself: if your computer has no Python 3.12, uv downloads it.

## 2. Install the packages

From the main folder of the repository:

```
uv sync --locked --project abdullah/setup
```

This installs the core: Streamlit, Gemini and `requests`. For your own add-on, add its group:

| Add-on | Command |
|---|---|
| MCP | `uv sync --locked --project abdullah/setup --group mcp` |
| FastAPI | `uv sync --locked --project abdullah/setup --group fastapi` |
| DuckDB | `uv sync --locked --project abdullah/setup --group duckdb` |
| LangGraph | `uv sync --locked --project abdullah/setup --group langgraph` |
| ChromaDB | `uv sync --locked --project abdullah/setup --group chromadb` |
| everything | `uv sync --locked --project abdullah/setup --all-groups` |

`uv sync` removes packages that are not in the command. To work with two add-ons, name both groups in one command.

Node-RED is not a Python package, so it is not here. ARTEX is not installed at all.

## 3. Check your computer

```
uv run --locked --project abdullah/setup python abdullah/setup/check.py
```

It compares your packages with `uv.lock` and calculates three PM2.5 means from the stored data. The last line should be `Everything is fine.` If not, send the whole output to the team on MS Teams.

## 4. Run a teammate's part

Kudret's screen:

```
uv run --locked --project abdullah/setup streamlit run kudret/demo/app.py
```

Alparslan's demo:

```
uv run --locked --project abdullah/setup --group mcp streamlit run alparslan/demo/app.py
```

## If you need a new package

Do not use `pip install`: only your computer would have it. Tell me on MS Teams, or add it yourself and commit both `pyproject.toml` and `uv.lock`:

```
uv add --project abdullah/setup --group duckdb <package>
```

## If something goes wrong

| What you see | What to do |
|---|---|
| `uv: command not found` or "not recognized" | close the terminal and open a new one |
| `The lockfile at uv.lock needs to be updated` | the list changed but the lock file did not. Get the newest files first. If it stays, tell me |
| a package fails to build on an older Mac with an Intel processor | known limit, see [uv-fit.md](../research/uv-fit.md#risks). Use a teammate's computer for the demo |
| it still does not work | delete the folder `abdullah/setup/.venv` and do step 2 again. Nothing else is lost |

## What is here

| File | What it is |
|---|---|
| `pyproject.toml` | Python 3.12 and the packages we ask for, with the owner of each |
| `uv.lock` | the exact versions; written by uv, never edited by hand |
| `check.py` | the check in step 3 |
