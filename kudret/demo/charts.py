"""The charts: lines over time, bars for a ranking, the map of provinces and the strip of twelve months."""

import altair as alt
import pandas as pd

MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
          "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
# One fixed order of colours: the first series is always blue, the second orange, and so on.
COLOURS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
# One hue from light (clean) to dark (polluted).
BLUES = ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"]
INK, QUIET = "#12294b", "#51657f"
COMMA = "replace(datum.label, '.', ',')"  # Turkish numbers: 12,5 and not 12.5


def number(value):
    return f"{value:.1f}".replace(".", ",")


def period(label):
    """'2025-12' becomes 'Ara 2025' and '2025-12-05' becomes '5 Ara'. Other labels stay as they are."""
    parts = label.split("-")
    if not all(part.isdigit() for part in parts) or len(parts) not in (2, 3):
        return label
    month = MONTHS[int(parts[1]) - 1][:3]
    return f"{month} {parts[0]}" if len(parts) == 2 else f"{int(parts[2])} {month}"


def long_month(label):
    """'2025-12' becomes 'Aralık 2025'."""
    return f"{MONTHS[int(label[5:7]) - 1]} {label[:4]}"


def day(text):
    """'2025-12-01' becomes '1 Ara 2025'."""
    return f"{period(text)} {text[:4]}"


def table(rows):
    """The rows of an answer as a table, with labels a person can read."""
    frame = pd.DataFrame(rows)
    frame["label"] = frame["label"].map(period)
    frame["text"] = frame["value"].map(number)
    return frame


def line_chart(rows, unit):
    frame = table(rows)
    names = list(frame["series"].unique())
    return alt.Chart(frame).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=70)).encode(
        x=alt.X("label:N", title=None, sort=list(frame["label"].unique()),
                axis=alt.Axis(labelAngle=-45, labelOverlap=True)),
        y=alt.Y("value:Q", title=unit, scale=alt.Scale(zero=True), axis=alt.Axis(labelExpr=COMMA, tickCount=5)),
        color=alt.Color("series:N", title=None, scale=alt.Scale(domain=names, range=COLOURS[:len(names)]),
                        legend=alt.Legend(orient="top") if len(names) > 1 else None),
        tooltip=[alt.Tooltip("series:N", title="Seri"), alt.Tooltip("label:N", title="Dönem"),
                 alt.Tooltip("text:N", title=unit)],
    ).properties(background="white", height=300)


def bar_chart(rows, unit):
    frame = table(rows)
    base = alt.Chart(frame).encode(
        y=alt.Y("label:N", title=None, sort=list(frame["label"])),
        x=alt.X("value:Q", title=unit, axis=alt.Axis(labelExpr=COMMA, tickCount=5)),
        tooltip=[alt.Tooltip("label:N", title="Yer"), alt.Tooltip("text:N", title=unit)])
    bars = base.mark_bar(color=COLOURS[0], cornerRadiusEnd=4, size=18)
    values = base.mark_text(align="left", dx=5, color=QUIET).encode(text="text:N")
    return (bars + values).properties(background="white", height=28 * len(frame) + 40)


def province_map(features, values, unit, highest):
    """Colour each province by its value. `highest` keeps the colours comparable from month to month."""
    shapes = [{"type": "Feature", "geometry": feature["geometry"], "city": feature["properties"]["city"],
               "value": values[feature["properties"]["city"]],
               "text": number(values[feature["properties"]["city"]])} for feature in features]
    return alt.Chart(alt.Data(values=shapes)).mark_geoshape(stroke="white", strokeWidth=0.7).encode(
        color=alt.Color("value:Q", title=unit, scale=alt.Scale(domain=[0, highest], range=BLUES),
                        legend=alt.Legend(orient="bottom", gradientLength=260, tickCount=5, labelExpr=COMMA)),
        tooltip=[alt.Tooltip("city:N", title="İl"), alt.Tooltip("text:N", title=unit)],
    ).project("mercator").properties(background="white", height=380)


def year_strip(rows, unit):
    """Twelve cells, one for each month: the darker the cell, the dirtier the air.

    The lightest colour stands for 5 µg/m³, the WHO guideline for long-term PM2.5.
    """
    frame = table(rows)
    frame["month"] = frame["label"].str[:3]
    dirtiest = frame["value"].max()
    base = alt.Chart(frame).encode(
        x=alt.X("month:N", title=None, sort=list(frame["month"]), scale=alt.Scale(paddingInner=0.08, paddingOuter=0),
                axis=alt.Axis(labelAngle=0, labelOverlap=False, labelFlush=False, labelColor=QUIET, domain=False, ticks=False,
                              labelFontSize=alt.ExprRef("width < 400 ? 10 : 13"))),
        tooltip=[alt.Tooltip("label:N", title="Ay"), alt.Tooltip("text:N", title=unit)])
    cells = base.mark_rect(cornerRadius=8).encode(
        color=alt.Color("value:Q", legend=None, scale=alt.Scale(domain=[5, dirtiest], range=BLUES)))
    values = base.mark_text(fontSize=alt.ExprRef("width < 400 ? 10 : 15"), fontWeight="bold").encode(
        text="text:N", color=alt.condition(alt.datum.value > (5 + dirtiest) / 2, alt.value("white"), alt.value(INK)))
    return (cells + values).properties(background="white", height=110)
