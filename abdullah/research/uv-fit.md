# Does uv fit HavaSor?

## What it is
uv is a tool that manages a Python project: it installs Python packages and writes their exact versions into a file, `uv.lock`, that is shared with the code ([docs](https://docs.astral.sh/uv/guides/projects/), Read).

## Its job in HavaSor (Idea)
Ten people write parts that have to run together on 3 January. uv gives them one list of packages and one command to install it. The user of HavaSor never sees it.

## What would be harder without it
- With "install the newest version", two people who install on different days can get different versions. This already happens here: Tuğba's notes use FastAPI 0.168.4, and on 27 December the newest version uv found was 0.169.0 (Checked).
- Kudret and Alparslan each have their own `pyproject.toml` and `uv.lock`. That is right for separate demos, but nothing there shows that all parts can live in one installation. The shared setup shows it: all 131 packages in the lock file fit together (Checked).

## Where it is not needed
- One person with one script does not need it.
- pip with a file of exact versions could also do the job. uv does it with fewer steps, and three of our folders already use or expect it.
- Node-RED is not a Python program. uv cannot install or manage it.
- It does not make our code correct. It only makes sure that we all run the same packages.

## Choices to make

| Choice | Suggestion (Idea) | Why |
|---|---|---|
| One setup or one per person | one shared setup; the demos keep their own until the parts are joined | the prototype is one program |
| Add-ons | one group for each | the core installs 51 packages, everything together 127 on Linux (Checked). ChromaDB alone brings 55 more, and the core should not wait for them |
| Versions | exact for the packages our plans name | an update in the last week can break the demo |
| Python | 3.12 | both demos ask for 3.12 or newer |
| Command | always `--locked` | uv then stops with an error instead of quietly changing `uv.lock` ([docs](https://docs.astral.sh/uv/concepts/projects/sync/), Read) |

## What was tried
All of this is **Checked**, on Linux with Python 3.12.3 and uv 0.11.32. Not yet tried on a real Windows computer or Mac.

| Test | Result |
|---|---|
| Install the core with an empty cache | 1.7 seconds on a fast connection; a home connection will be slower |
| [check.py](../setup/check.py) with the core, and with all groups | versions match; PM2.5 means 18.7 (Ankara), 21.3 (İstanbul), 16.7 (İzmir), as in the team document |
| Kudret's `test_app.py` in the shared setup | all 7 checks passed |
| Alparslan's three test files in the shared setup | all passed (54 of 54 questions, 81 of 81 provinces, all tool checks) |
| Start both screens from the shared setup | both servers answered |
| Change a version in `pyproject.toml` without updating `uv.lock` | `uv sync --locked` refused |
| Install another version of `requests` by hand | `uv sync --locked` put the right version back |
| Ask uv if ready-made packages exist for other computers | Windows: yes. Mac with an Apple chip: yes; ChromaDB needs macOS 14 or newer. Mac with an Intel chip: no, see Risks |

FastAPI, DuckDB, LangGraph and ChromaDB were only installed and imported together. Their real parts do not exist in the repository yet.

## What it needs and gives
- **Needs:** the package names and versions from each owner, and that everyone uses the shared setup and not `pip install`.
- **Gives:** one install command, a check, and the exact package list for the technical documentation and the security check. Details are in [plan.md](../plan.md).

## Smallest version for 3 January 2027
The core group installs on the computer that shows the demo, and the joined prototype starts from it. Everything else is extra.

## Risks

| Risk | What I would do (Idea) |
|---|---|
| Someone does not use it, or changes the list without the lock file | the check shows a difference; `--locked` refuses an old lock file |
| `cryptography`, which Gemini's package needs, has no ready-made version for Macs with an Intel chip, so it would have to be built there | ask early if anyone has one; show the demo on another computer |
| An add-on needs a version that does not fit the core | the lock file fails on my computer first; the add-on is then shown on its own |
| No internet on the day of the demo | install the day before; the packages are then already on the computer |
| The lock file also keeps old, unsafe versions | fine for a one-week prototype; update before any real use |

## Still open
- Which version and extra packages LangGraph needs to talk to Gemini.
- If the setup moves to the main folder of the repository.

## Sources
- [uv: working on projects](https://docs.astral.sh/uv/guides/projects/)
- [uv: locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)
- [uv: how versions are chosen](https://docs.astral.sh/uv/concepts/resolution/) (one lock file for all operating systems)
- [uv: installation](https://docs.astral.sh/uv/getting-started/installation/)
