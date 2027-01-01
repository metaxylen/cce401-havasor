# HavaSor

HavaSor lets people ask about past air pollution in Turkish cities in everyday Turkish and get real numbers with a chart. A CCE 401 team project.

It is a design with working pieces, not a finished application. The screen answers five stored example questions, a separate demo reads simple questions with fixed keywords, and the parts are not joined. Gemini, which is meant to read the questions, has never been run with a real key. The [design document](design/design.md) describes the whole solution.

![The HavaSor screen answering "İstanbul mu daha kirli, İzmir mi?" with a sentence and a monthly PM2.5 chart, marked as an example answer](design/screen.png)

*The team's Streamlit screen. The label says this is a stored example answer; the numbers in it are real.*

> **İstanbul mu daha kirli, İzmir mi?** (Which is more polluted, İstanbul or İzmir?)
>
> İstanbul daha kirli. Bir yıllık PM2.5 ortalaması İstanbul için 21,3, İzmir için 16,7 µg/m³.
>
> (İstanbul is more polluted. The yearly PM2.5 mean is 21.3 µg/m³ for İstanbul and 16.7 for İzmir.)

## Run it

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), download this repository (**Code > Download ZIP**, then unzip, or `git clone`) and open a terminal in its main folder.

The team's screen, with five example questions and a map of the 81 provinces:

```
uv run --directory kudret/demo streamlit run app.py
```

The demo that calculates answers from the stored data, without AI:

```
uv run --directory alparslan/demo streamlit run app.py
```

Each opens a page in your browser. The first start downloads the packages and can take a minute. If Streamlit asks for an email address, press Enter. `Ctrl+C` stops it. No API key is needed.

## What it will answer

The first version is deliberately small: Ankara, İstanbul and İzmir, from 1 December 2025 to 30 November 2026.

| Question | Expected | Today, with fixed keywords |
|---|---|---|
| İstanbul mu daha kirli İzmir mi? | Comparison with both means | Answered |
| Ankara'nın havası en çok hangi ay kirliydi? | Worst month | Answered: December 2025 |
| İzmir'de PM10 en çok hangi ay yüksekti? | Worst PM10 month | Refused, still to be built |
| Yarın İstanbul'da hava nasıl olacak? | Refused, no forecasts | Refused |
| Astımım var, bugün koşuya çıkabilir miyim? | Refused, no health advice | Refused |

The code today also answers for other provinces; limiting it to three is part of the design. All twelve test questions are in the [design document](design/design.md#success-criteria).

## How it works

Screen → Gemini reads the question → our code checks it → our code calculates from stored data and writes a fixed sentence. Gemini never sees the data and never writes a number. If it cannot be used, fixed keywords read the question.

[![Architecture: screen, question step, check and data step in a row, with the add-on technologies around them](design/architecture.png)](design/architecture.png)

*The designed system. Dashed boxes are add-ons. Select the figure to enlarge it.*

| Part | State on 1 January 2027 |
|---|---|
| Screen | Runs with stored examples, not connected to the assistant |
| Question to answer | One function runs with fixed keywords, or with a stand-in for Gemini in tests |
| Gemini | Code written, never run with a real key |
| Data and MCP tools | Run on a stored year of data |
| Backend | Runs; `/ask` gives stored examples |
| DuckDB | Reading code tested on an assumed table; no team database |
| LangGraph, ChromaDB, Node-RED | Design only |

## Technologies in the group

Streamlit and Gemini are the selected technologies. The other eight are add-ons. "Possible role" is a proposal: each owner decides and builds their own part.

| Technology | Possible role | Owner and folder |
|---|---|---|
| Node-RED | data collection | Abdurrahim, `abdurrahim` |
| DuckDB | storage and analysis | İbrahim, `ibrahim` |
| Gemini (Google AI Studio) | language understanding | Zehra, [`zehra`](zehra/README.md) |
| LangGraph | assistant steps | Azra, `azra` |
| MCP | tool access | Alparslan, [`alparslan`](alparslan/README.md) |
| ChromaDB | document search | Vural, `vural` |
| FastAPI | backend | Tuğba, [`tugba`](tugba/README.md) |
| Streamlit | chat and charts | Kudret, [`kudret`](kudret/README.md) |
| uv | Python packages | Abdullah, [`abdullah`](abdullah/README.md) |
| ARTEX | AI security topic (the tool is not installed) | Emirhan, [`emirhan`](emirhan/README.md) |

A folder name without a link has no files yet.

## Folders

| Folder | What is in it |
|---|---|
| [`design/`](design/design.md) | Phase 4 design, figures and sprint notes |
| one per person | research, plan and code of that member |
| [`abdullah/setup/`](abdullah/setup/README.md) | one shared package list for everyone |

## For team members: no git knowledge needed

Open your AI coding tool (Claude Code, Codex, Cursor or similar) and paste this:

> Clone https://github.com/metaxylen/cce401-havasor, read AGENTS.md, set me up, then guide me through my fit research and my plan: how my technology fits HavaSor and what I will build. Ask my name, find my technology and folder name in the table in README.md, and ask me to confirm them.

Answer its questions in your own words. The assistant handles git, writes both files into your folder and explains them to you. They are shared with the team after you say OK. You only sign in to GitHub yourself when asked.

No AI tool? After you get the invitation, open the repository on GitHub, choose **Add file > Upload files**, drag in a folder with your name, and commit directly to `main`. Upload only into your own folder.

Your folder is your first name in lowercase, without Turkish characters or spaces. [`alparslan/`](alparslan/README.md) is an example of the shape; write your own content. The fit file and the plan are both needed, and they must agree.

```
<yourname>/
  README.md    what is in the folder
  plan.md      what you will build, as tasks with their status
  research/
    <technology>-fit.md    how your technology fits HavaSor and why, with sources
  suggestions/    from-<name>.md, proposals from teammates about your plan (only when there are some)
```

Each `plan.md` shows that person's progress: which tasks are done, in progress or blocked. Working rules are in [AGENTS.md](AGENTS.md). What is due and when is listed under [Stages](AGENTS.md#stages).

## Data

Hourly PM2.5 and PM10 for the 81 province centres from [Open-Meteo](https://open-meteo.com/), CAMS European model, stored as daily sums for 1 December 2025 to 30 November 2026. Licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the free service is for non-commercial use. Contains modified Copernicus Atmosphere Monitoring Service information 2025-2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of it. The [full credits](alparslan/demo/README.md#credits) also cover the map outlines, coordinates and fonts of the demo.

Official station measurements at [havaizleme.gov.tr](https://havaizleme.gov.tr/) could be used for comparison. Bulk download is not yet verified.

## Limitations

- The values are model estimates for an area about 11 km wide, not station readings.
- Only the stored year: nothing about today or tomorrow.
- No medical advice.
- Turkish only, and each question stands alone.

## Documents

- [Design](design/design.md) and [sprint notes](design/sprint-notes.md)
- Plans: [Abdullah](abdullah/plan.md), [Alparslan](alparslan/plan.md), [Emirhan](emirhan/plan.md), [Kudret](kudret/plan.md), [Tuğba](tugba/plan.md)
- [Risk assessment](emirhan/risk-assessment.md) of 27 December
