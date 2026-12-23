# HavaSor

An AI-assisted air quality and weather assistant for cities in Turkey. A CCE 401 team project.

**Stage:** research, until 27 December 2026. The only code so far is demos in personal folders. Due on the 27th: the Team Problem Definition and Solution Plan and the Team Role Allocation Chart. Due on 3 January 2027: the working prototype, the Team Report, each student's Individual Reflection Report and a final presentation. Details are in [AGENTS.md](AGENTS.md#stages).

## I don't know git, what do I do?

Open your AI coding tool (Claude Code, Codex, Cursor or similar) and paste this:

> Clone https://github.com/metaxylen/cce401-havasor, read AGENTS.md, set me up, then guide me through my fit research and my plan: how my technology fits HavaSor and what I will build. Ask my name, find my technology and folder name in the table in README.md, and ask me to confirm them.

Answer its questions in your own words. The assistant handles git, writes both files into your folder and explains them to you. They are shared with the team after you say OK. You only sign in to GitHub yourself when asked.

No AI tool? After you get the invitation, open the repository on GitHub, choose **Add file > Upload files**, drag in a folder with your name, and commit directly to `main`. Upload only into your own folder.

## Folders

One folder per person. Use your first name in lowercase, without Turkish characters or spaces. [`alparslan/`](alparslan/README.md) is an example of the shape; write your own content. The fit file and the plan are both needed, and they must agree.

```
<yourname>/
  README.md    what is in the folder
  plan.md      what you will build, as tasks with their status
  research/
    <technology>-fit.md    how your technology fits HavaSor and why, with sources
  suggestions/    from-<name>.md, proposals from teammates about your plan (only when there are some)
```

Each `plan.md` shows that person's progress: open it to see which tasks are done, in progress or blocked.

Working rules are in [AGENTS.md](AGENTS.md).

## The idea

Air pollution data is public, but it mostly comes as tables and numbers. Someone who does not know SQL or programming cannot easily get an answer from it.

These points come from a first draft. The team can change any of them.

- Ask questions in everyday Turkish and get real numbers with a chart.
- Explain topics such as what PM2.5 is, using health guideline documents.
- Start small: 3 to 5 cities, one year of data, about 10 example questions.

Example: "İstanbul mu daha kirli, İzmir mi?" (Which is more polluted, Istanbul or Izmir?)

## Technologies in the group

| Technology | Owner | Folder | Possible role |
|---|---|---|---|
| Node-RED | Abdurrahim | `abdurrahim` | data collection |
| DuckDB | İbrahim | `ibrahim` | storage and analysis |
| Google AI Studio (Gemini) | Zehra | `zehra` | language understanding |
| LangGraph | Azra | `azra` | assistant steps |
| MCP | Alparslan | [`alparslan`](alparslan/README.md) | tool access |
| ChromaDB | Vural | `vural` | document search |
| FastAPI | Tuğba | `tugba` | backend |
| Streamlit | Kudret | `kudret` | chat and charts |
| uv | Abdullah | `abdullah` | Python packages |
| ARTEX | Emirhan | `emirhan` | AI security topic |

"Possible role" is only a proposal: each owner decides and builds their own part.

## Possible data sources

- [Open-Meteo](https://open-meteo.com/): air quality and historical weather. The air quality values are model estimates, not sensor readings.
- [havaizleme.gov.tr](https://havaizleme.gov.tr/): official station measurements for comparison. Bulk download is not yet verified.
