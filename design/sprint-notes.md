# Sprint notes

Short notes for the two weeks of team work, written on 1 January 2027 from the repository. The design is in [design.md](design.md).

## Sprint 1: 21 to 27 December 2026

The repository starts on 23 December.

**Learned**

- The air values are CAMS model estimates for areas of about 11 km, not station readings ([data notes](../alparslan/research/data.md)).
- A data tool should return a summary, not raw rows.
- A DuckDB file opened read-only could still read and write local files until two more settings were changed ([tests](../alparslan/research/tests.md)).
- Web and model tools need our own checks on what they receive ([FastAPI](../tugba/research/fastapi-fit.md), [security check](../emirhan/research/security-check.md)).

**Attempted and failed**

- The first tool server rejected "İstanbul" because of its spelling. Fixed.
- One adapter library did not load with our MCP version.
- The data for Kars came from Karşıyaka in İzmir. Fixed and tested.
- Some date formats gave a wrong average, and everyday words were read as province names. Fixed.
- The shared setup was tried on Linux only.

**Decisions**

| Decision | Reason |
|---|---|
| Core: Streamlit, Gemini and a data step; the rest are add-ons | No add-on may block the first version |
| PM2.5 and PM10, three cities, one stored year | A small promise can be checked |
| Fixed data functions, no queries written by the model | A valid query can still give a wrong number |
| Screen and backend use the same answer fields | Each can be built separately |
| ARTEX is not installed; we test our own application | It is an attack tool |

**Learning needs:** fixed-form output from Gemini, Turkish document search, LangGraph connections, installation on other systems, joining the parts.

## Sprint 2: 28 December 2026 to 3 January 2027, up to 1 January

A weekly meeting was planned for 2 January; it had not been held when this was written.

**Learned**

- Phase 4 asks for a justified design, not working code.
- The Gemini terms require users to be 18 or over, forbid medical advice and allow Google to use free-tier text.
- A passed test can prove less than it seems: one security case was refused for the wrong reason.

**Attempted and failed**

- Joining the core by 1 January: not done. Screen, backend and real Gemini are still separate.
- Gemini in the flow: not run with a real key.
- PM10 comparison and PM10 worst month: refused, still to be built.
- Seven monthly values were 0.1 wrong through double rounding. Fixed.
- A check of the example answers against a new data download: not done.

**Decisions**

| Decision | Reason |
|---|---|
| Hand in a justified design with the demos as evidence | The announcement asks for it |
| Gemini only fills a form | It cannot change a number |
| Add `question` and `pollutant` to the form | Unusual worst-month wording gets the yearly average today |
| City names stay free text, checked in code | Any spelling works; other places are refused |
| Keyword reader when Gemini fails | Common questions still get an answer |

**Role changes**

| Date | Member | Duty before | Added duty | Reason |
|---|---|---|---|---|
| 31 December | Abdullah | Weekly sprint reports | First drafts of the prototype file and team report | The announcement changed what had to be handed in |
| 1 January | Alparslan | Meeting notes, role change log, submission | Checking the drafts against the repository and editing the final versions | The submitted versions must agree with the repository |

**Learning needs:** how Gemini reads Turkish air questions and attack questions, PM10 questions, joining screen, backend and assistant with a request limit, comparison with station readings, DuckDB security beyond read-only.
