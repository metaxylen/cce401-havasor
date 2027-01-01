# Data contract: how a question travels through HavaSor (proposal)

**This is Alparslan's proposal. Nothing here is agreed until the team says so.** It covers the air quality core only.

```
Turkish question -> Gemini -> adapter -> MCP tool -> data
                    3 fields  tool call   numbers
```

## 1. What Gemini returns
The same three fields as in [Zehra's notebook](../zehra/HavaSor_Test.ipynb). The one change we ask for: `city` can be a list.

| Field | Value |
|---|---|
| `city` | `"Ankara"`, or a list such as `["İstanbul", "İzmir"]`, or `null` |
| `time` | the time words as the user wrote them (`"Ocak ayında"`, `"kışın"`, `"2026-03-05"`), or `null` |
| `intent` | `"air_quality"`, `"weather"`, `"both"` or `"unknown"` |

Whoever calls the adapter also passes the **question itself**, so a word Gemini dropped ("yarın") is still seen.

The [Phase 4 design](../design/design.md#the-gemini-form) adds two fields, `question` and `pollutant`. The code does not have them yet.

## 2. What the adapter answers
[`plan_call(fields, question)`](demo/adapter.py) returns one of three things:
- `{"action": "call", "tool": ..., "arguments": {...}, "notes": [...]}`: run the tool, and show the notes with the answer.
- `{"action": "ask", "message": "..."}`: ask the user this question. We never guess.
- `{"action": "refuse", "message": "..."}`: say why we cannot answer.

A follow-up to `ask` must be a full new question; the adapter does not remember the earlier one.

## 3. The tools
Dates are `YYYY-MM-DD`, both ends included. City names are the Turkish province names.

| Tool | Arguments | Used when |
|---|---|---|
| `air_summary` | `city`, `start`, `end`, `group_by` (`"day"` or `"month"`) | one city |
| `compare_cities` | `cities` (2 to 4), `start`, `end` | several cities |
| `air_map` | `start`, `end` | all provinces: the map, and "which province or month is the most polluted?" |

## 4. What a tool returns
- Always: `start`, `end`, `hours_expected`, `rows`, `unit` (`µg/m³`), `source`, `kind` (`model estimate`), `time_zone`.
- `air_summary`: also `city`, `pm2_5_mean`, `pm10_mean`, `hours`. Each row is one `period` with its own means and `hours`.
- `compare_cities`: each row is one city with its means, `hours` and `months`.
- `air_map`: also `months`; each row is one city, dirtiest first, with `monthly_pm2_5`.
- `hours` lower than `hours_expected` means data is missing. Say so in the answer. Missing is never zero.

## 5. Errors and refusals
| Case | Who says it | Result |
|---|---|---|
| Health question; today, now or the future | adapter | `refuse` |
| Weather only; not about air; not a province; days, hours or districts | adapter | `refuse` |
| Outside the dates we have | adapter, tool | `refuse`, tool error |
| Vague time ("geçen kış"), no city, a city Gemini missed, more than 4 cities | adapter | `ask` |
| Unknown city, bad date or wrong type sent to a tool; no data; database busy | tool | MCP error with a reason in English |

A tool error is shown to the user as "we could not get the data", never replaced by a number.

## 6. Three examples from our Phase 3 document
Real output of the stored demo data, shortened.

**"İstanbul mu daha kirli İzmir mi?"**
```
Gemini : {"city": ["İstanbul", "İzmir"], "time": null, "intent": "air_quality"}
Call   : compare_cities(cities=["İstanbul", "İzmir"], start="2025-12-01", end="2026-11-30")
Result : İstanbul pm2_5_mean 21.274, İzmir 16.654, hours 8760 of 8760 each
Note   : no time was given, so all the data was used
```
**"Ankara'nın havası en çok hangi ay kirliydi?"**
```
Gemini : {"city": "Ankara", "time": "hangi ay", "intent": "air_quality"}
Call   : air_summary(city="Ankara", start="2025-12-01", end="2026-11-30", group_by="month")
Result : year mean 18.727; 12 month rows; highest is 2025-12 with 40.49
```
[assistant.py](demo/assistant.py) picks the highest month from `rows`.

**"Astımım var, bugün koşuya çıkabilir miyim?"**
```
Gemini : {"city": null, "time": "bugün", "intent": "both"}
Adapter: refuse, "Sağlık sorularını cevaplayamıyorum; ben doktor değilim."
Call   : none
```

## 7. The data table (İbrahim owns it; this is only my assumption)
`air(city VARCHAR, time TIMESTAMP, pm2_5 DOUBLE, pm10 DOUBLE)`: one row per city per hour, Türkiye local time without a zone, Turkish city names, µg/m³, `NULL` when missing. Everyone opens the file read-only, and it cannot be read while another program is writing to it.

## 8. The team decides
1. Is this output from Gemini right, and who writes the final Turkish sentence? My code uses fixed patterns ([assistant.py](demo/assistant.py)), so a model cannot change a number.
2. Do tools read the database themselves (my code and the FastAPI plan) or ask the backend (Phase 3 draft, A.3)?
3. No time given: use all the data and say so (my code), or ask?
4. Do we answer "which city is the most polluted?" My code now does, from the words of the question, so Gemini needs no new field. Is that fine?
5. Is the table in section 7 right, and when does Node-RED write to it?
