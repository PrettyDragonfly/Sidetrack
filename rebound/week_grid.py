from collections import Counter
from datetime import date, timedelta
from html import escape

COLORS = {
    "Cheerleading": "#E9A0A6", "Running": "#E9B872", "Swimming": "#93BFD1",
    "Strength": "#BBA0CC", "Hiking": "#9DBF8E", "Skiing": "#A9D6D6",
    "Rest / Rehab": "#D9CBB0", "Other": "#CFC8BD",
}
PX_PER_HOUR = 42


def to_minutes(text):
    return int(text[:2]) * 60 + int(text[3:5]) if text else None


def day_events(key, planned, done):
    events = []
    remaining = Counter()
    for a in done:
        if a["start_time"].startswith(key) and a["sport"] != "walking":
            start = to_minutes(a["start_time"][11:16])
            end = start + round((a["duration_s"] or 0) / 60)
            events.append({"sport": a["group"], "start": start, "end": end,
                           "state": "done"})
            remaining[a["group"]] += 1
    for s in planned:
        if s["date"] != key:
            continue
        if remaining[s["sport"]] > 0:
            remaining[s["sport"]] -= 1
            continue
        start = to_minutes(s["start_time"])
        end = to_minutes(s["end_time"])
        if start is not None and end is None:
            end = start + 60
        if s["status"] == "done":
            state = "done"
        elif s["status"] == "skipped" or key < date.today().isoformat():
            state = "missed"
        else:
            state = "planned"
        events.append({"sport": s["sport"], "start": start, "end": end,
                       "state": state})
    return events


def add_lanes(events):
    """Put overlapping events side by side."""
    cluster, ends, cluster_end = [], [], 0
    for event in sorted(events, key=lambda e: e["start"]):
        if cluster and event["start"] >= cluster_end:
            for e in cluster:
                e["lanes"] = len(ends)
            cluster, ends = [], []
        free = next((i for i, end in enumerate(ends) if end <= event["start"]), None)
        if free is None:
            free = len(ends)
            ends.append(event["end"])
        else:
            ends[free] = event["end"]
        event["lane"] = free
        cluster.append(event)
        cluster_end = max(ends)
    for e in cluster:
        e["lanes"] = len(ends)


def block(event, extra):
    color = COLORS.get(event["sport"], COLORS["Other"])
    look = {
        "done": f"background:{color};border:2px solid {color};",
        "planned": f"background:#FFFDF8;border:2px dashed {color};",
        "missed": "background:#E6E2DA;border:2px dashed #BDB7AC;color:#8A857C;",
    }[event["state"]]
    text = escape(event["sport"])
    if event["start"] is not None:
        text = f"{event['start'] // 60:02d}:{event['start'] % 60:02d}<br>{text}"
    return f"<div class='wk-event' title='{escape(event['sport'])}' style='{look}{extra}'>{text}</div>"


def render_week(monday, planned, done):
    days = [monday + timedelta(days=i) for i in range(7)]
    events = [day_events(d.isoformat(), planned, done) for d in days]
    timed = [e for day in events for e in day if e["start"] is not None]
    first = min([8 * 60] + [e["start"] for e in timed]) // 60
    last = -(-max([22 * 60] + [e["end"] for e in timed]) // 60)
    height = (last - first) * PX_PER_HOUR

    head, anytime, body = "<div></div>", "<div></div>", ""
    hours = "".join(
        f"<span style='top:{(h - first) * PX_PER_HOUR}px'>{h}h</span>"
        for h in range(first, last)
    )
    body += f"<div class='wk-hours' style='height:{height}px'>{hours}</div>"

    for day, day_list in zip(days, events):
        today = " wk-today" if day == date.today() else ""
        head += f"<div class='wk-head{today}'>{day:%a}<br>{day:%d/%m}</div>"
        free = "".join(block(e, "") for e in day_list if e["start"] is None)
        anytime += f"<div class='wk-any{today}'>{free}</div>"

        with_time = [e for e in day_list if e["start"] is not None]
        add_lanes(with_time)
        blocks = ""
        for e in with_time:
            top = (e["start"] - first * 60) * PX_PER_HOUR / 60
            size = max((e["end"] - e["start"]) * PX_PER_HOUR / 60, 30)
            width = 100 / e["lanes"]
            blocks += block(e, f"position:absolute;top:{top}px;height:{size}px;"
                               f"left:{e['lane'] * width}%;width:{width}%;")
        body += f"<div class='wk-day{today}' style='height:{height}px'>{blocks}</div>"

    style = f"""<style>
    .wk-scroll {{overflow-x:auto;}}
    .wk {{display:grid;grid-template-columns:34px repeat(7,minmax(70px,1fr));
          column-gap:4px;font-size:12px;}}
    .wk-head {{text-align:center;font-weight:700;padding:6px;border-radius:12px 12px 0 0;}}
    .wk-any {{padding:2px;}}
    .wk-day {{position:relative;background:repeating-linear-gradient(
          transparent 0 {PX_PER_HOUR - 1}px,#EADFCB {PX_PER_HOUR - 1}px {PX_PER_HOUR}px);}}
    .wk-today {{background-color:#FCE9B9;}}
    .wk-hours {{position:relative;color:#8A857C;}}
    .wk-hours span {{position:absolute;}}
    .wk-event {{box-sizing:border-box;border-radius:8px;padding:2px 4px;
          overflow:hidden;line-height:1.25;margin-bottom:2px;}}
    </style>"""
    return f"{style}<div class='wk-scroll'><div class='wk'>{head}{anytime}{body}</div></div>"
