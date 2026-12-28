"""Rebuild the public planning files from the same feeds as the conference and company pages."""
from collections import Counter
import datetime as dt
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qsl, urlsplit, urlencode
from zoneinfo import ZoneInfo

from workbook import write_book

HERE = Path(__file__).parent
DATA = HERE / "data"
RAW = "https://raw.githubusercontent.com/founden-bot/jpm-healthcare-conference-2027/main/data/"
LITE = "https://lite.datasette.io/?ref=stable&url=" + RAW + "jpm2027.db&metadata=" + RAW + "metadata.json#/jpm2027/"
XLSX = RAW + "jpm-2027-planner.xlsx"
CAMPAIGN = "jpm-2027-planner"


def link(url, channel):
    target = urlsplit(url)
    query = dict(parse_qsl(target.query, keep_blank_values=True))
    query.update(utm_source=channel, utm_medium="dataset", utm_campaign=CAMPAIGN)
    return target._replace(query=urlencode(query)).geturl()


def unique(rows):
    by_url = {row["url"]: row for row in rows}
    if not rows or len(by_url) != len(rows):
        raise ValueError("Empty feed or duplicate evidence pages")
    return by_url


def prepare(agenda, events, filings):
    site = urlsplit(agenda["page"])
    origin = f"{site.scheme}://{site.netloc}"
    if site.scheme != "https" or not all(f["page"].startswith(origin + "/") for f in (events, filings)):
        raise ValueError("Mismatched sources")
    speakers = unique(agenda["presenters"])
    decisions = unique(filings["decisions"])
    if (len(speakers) != agenda["count"] or len(decisions) != filings["count"]
            or len(events["companies"]) != events["companies_count"]):
        raise ValueError("Truncated input")
    by_talk, by_event = {}, {}
    for c in events["companies"]:
        for e in c["events"]:
            target = e["url"]
            if target in by_event or not target.startswith(origin + "/"):
                raise ValueError("Duplicate or unknown event URL")
            by_event[target] = e
            if e["kind"] == "conference talk":
                if target not in speakers or e["no_later_than"] != speakers[target]["day"]:
                    raise ValueError("The calendar and agenda disagree. Refresh both feeds.")
                by_talk[target] = c
            elif e["kind"] == "FDA decision":
                if decisions[target]["status"] != "waiting":
                    raise ValueError("The filing status changed between reads")
            elif e["kind"] != "trial result":
                raise ValueError("Unrecognized calendar entry")
    if len(by_event) != events["events_count"] or not by_talk:
        raise ValueError("Check company calendar coverage")
    talks, brief, q1 = [], [], []
    # The calendar already identifies companies. Never infer a match from similar names or drug names.
    times = Counter(p["starts_at"] for p in speakers.values() if p["starts_at"])
    for url, p in speakers.items():
        if not url.startswith(origin + "/") or p["day"] not in agenda["conference"]["days"]:
            raise ValueError("Check the session date or source")
        start = p["starts_at"]
        et = None
        if start:
            at = dt.datetime.fromisoformat(start.replace("Z", "+00:00"))
            pt = at.astimezone(ZoneInfo("America/Los_Angeles"))
            if pt.strftime("%Y-%m-%d %H:%M") != p["day"] + " " + p["time_pt"]:
                raise ValueError("Check session time zones")
            et = at.astimezone(ZoneInfo("America/New_York")).strftime("%H:%M")
        c = by_talk.get(url, {})
        ticker = p.get("ticker") or c.get("ticker") or p.get("listing")
        items = [e for e in c.get("events", []) if e["kind"] != "conference talk"]
        fda = sum(e["kind"] == "FDA decision" for e in items)
        talks.append(dict(day=p["day"], pt=p["time_pt"], et=et, company=p["company"],
                          ticker=ticker, fda=fda, trials=len(items)-fda,
                          other_starts=times[start]-1 if start else None,
                          schedule=url, speaker=p["speaker"], session=p["format"]))
        for e in items:
            filing = decisions.get(e["url"], {})
            brief.append(dict(company=p["company"], ticker=ticker, day=p["day"], pt=p["time_pt"],
                              kind=e["kind"], timing=e["when"], event=e["what"], evidence=e["url"],
                              detail=e["detail"], schedule=url, fda_target=filing.get("date")))
    for url, d in decisions.items():
        if (d["status"] == "waiting" and url in by_event
                and re.fullmatch(r"2027-(?:Q1|0[1-3](?:-[0-3][0-9])?)", d["date"])):
            e = by_event[url]
            q1.append(dict(target=d["date"], company=d["company"], ticker=d.get("ticker"),
                           drug=d["drug"], indication=d["for"], evidence=url))
    if not q1 or not brief:
        raise ValueError("Missing linked evidence")
    q1.sort(key=lambda r: (r["target"], r["company"], r["drug"]))
    stats = dict(talks=len(talks), matched=sum(t["fda"]+t["trials"] > 0 for t in talks),
                 fda=sum(t["fda"] for t in talks), trials=sum(t["trials"] for t in talks),
                 parallel=sum(n>1 for n in times.values()), q1=len(q1),
                 days=sum(len(q["target"])==10 for q in q1))
    meta = dict(source=agenda["source"], agenda=agenda["page"], index=events["page"], fda=filings["page"],
                pro=origin + "/pricing", checked=agenda["read_on"], checked_fda=filings["read_on"],
                checked_events=events["read_on"], stats=stats)
    return meta, {"talks": talks, "briefing": brief, "q1_fda": q1}


def database(meta, tables):
    where = DATA / "jpm2027.db"
    temp = where.with_suffix(".tmp")
    temp.unlink(missing_ok=True)
    conn = sqlite3.connect(temp)
    try:
        for name, rows in tables.items():
            cols = list(rows[0])
            integer = {"fda", "trials", "other_starts"}
            fields = ", ".join(k + (" INTEGER" if k in integer else " TEXT") for k in cols)
            conn.execute(f"CREATE TABLE {name} ({fields})")
            placeholders = ",".join("?" for _ in cols)
            conn.executemany(f"INSERT INTO {name} VALUES ({placeholders})", [
                [link(r[k], "datasette") if k in ("schedule", "evidence") else r[k] for k in cols]
                for r in rows])
        conn.executescript("""
            CREATE UNIQUE INDEX talk_url ON talks(schedule);
            CREATE UNIQUE INDEX event_url ON briefing(evidence);
            CREATE UNIQUE INDEX filing_url ON q1_fda(evidence);
            CREATE VIEW same_start AS
                SELECT day, pt, et, company, ticker, other_starts, fda, trials, schedule
                FROM talks WHERE other_starts > 0 ORDER BY day, pt, company;
            CREATE VIEW presenter_watchlist AS
                SELECT company, ticker, day, pt, et, fda, trials, schedule FROM talks
                WHERE fda + trials > 0 ORDER BY day, pt, company;
            CREATE VIEW q1_at_jpm AS
                SELECT q.target, b.company, b.ticker, b.day, b.pt, q.drug, q.indication, q.evidence, b.schedule
                FROM q1_fda q JOIN briefing b ON q.evidence=b.evidence ORDER BY q.target, b.company;
            CREATE TABLE resources (resource TEXT, url TEXT, checked_on TEXT);
        """)
        conn.executemany("INSERT INTO resources VALUES (?, ?, ?)", [
            (title, link(meta[key], "datasette"), meta.get(date)) for title, key, date in [
                ("Conference schedule", "agenda", "checked"), ("Company evidence", "index", "checked_events"),
                ("FDA dates", "fda", "checked_fda"), ("Pro alerts and team access", "pro", None)]])
        conn.commit()
        assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert conn.execute("SELECT COUNT(*) FROM presenter_watchlist").fetchone()[0] == meta["stats"]["matched"]
        assert conn.execute("SELECT COUNT(*) FROM briefing JOIN talks USING(schedule)").fetchone()[0] == len(tables["briefing"])
    finally:
        conn.close()
    temp.replace(where)
    summary = ("PT is San Francisco time. ET is New York time. Dates may change. "
               "Topics are not confirmed for the talks.")
    about = {
        "talks": "All listed talks. Other starts counts other speakers starting at the same time.",
        "same_start": "Talks with identical start times. Overlaps with different starts are not included.",
        "presenter_watchlist": "Presenters with at least one pending FDA target or expected trial result in the index.",
        "briefing": "One row per upcoming filing or expected result for a presenter. Open evidence for the source.",
        "q1_fda": "Pending January to March 2027 FDA targets across all indexed companies. A month or quarter has no exact day.",
        "q1_at_jpm": "Q1 FDA filings from companies with an announced talk. Each row is a filing.",
        "resources": "Open the current lists or see the plans for same-day alerts.",
    }
    def description(text):
        return (f'<p><strong>JPM Healthcare 2027</strong> · {meta["source"]} · Schedule checked {meta["checked"]}</p>'
                f'<p>{text} {summary}</p><p><a href="{link(meta["index"], "datasette")}">Live evidence index</a> · '
                f'<a href="{link(meta["pro"], "datasette")}">Pro alerts and team plans</a> · <a href="{XLSX}">Excel planner</a></p>')
    config = dict(title="JPM Healthcare 2027 meeting planner", source=meta["source"],
                  source_url=link(meta["agenda"], "datasette"),
                  description_html=description("Choose a table to filter or export it."),
                  tables={k:dict(description_html=description(v)) for k,v in about.items()})
    (DATA / "metadata.json").write_text(json.dumps({"databases":{"jpm2027":config}}, indent=2)+"\n")


def publish(agenda, events, filings):
    meta, tables = prepare(agenda, events, filings)
    database(meta, tables)
    write_book(meta, tables, lambda url: link(url, "excel"))
    n = meta["stats"]
    def compact(table, columns):
        return LITE + table + "?" + urlencode({"_col":columns.split()},doseq=True)
    return f"""### Plan coverage by company

[Download the Excel planner]({XLSX}) · [Filter the linked events in your browser]({compact('briefing', 'company ticker timing event evidence')}) · [Get the SQLite file]({RAW}jpm2027.db)

Of {n['talks']} presenters, **{n['matched']}** have a pending FDA target or an expected trial result in the index. They account for {n['fda']} filings and {n['trials']} expected readouts. Use the listed events to prepare questions. The companies have not necessarily said they will discuss them at JPM.

- **Divide the talks.** There are [multiple talks at {n['parallel']} different start times]({LITE}same_start). In Excel, choose Attend and enter an owner on Agenda. The sheet flags identical starts for the same person. It cannot catch overlaps with different starts.
- **Look up a company.** [Filter presenters with upcoming events]({LITE}presenter_watchlist) or open Briefing in Excel. The evidence link on each row leads to the announcement and its context.
- **Check the first quarter.** The [Q1 FDA list]({LITE}q1_fda) covers {n['q1']} pending filings across all companies in the index. Of those, {n['days']} have a specific target day. [See only those with a JPM talk]({compact('q1_at_jpm', 'target company ticker day pt drug evidence')}). Targets can move. Separate applications for the same drug appear separately.

Browser tables run locally with Datasette Lite. The first load downloads its software and the database. No account is required. Times are local to San Francisco (PT) and New York (ET).

Schedule checked {meta['checked']}. FDA list checked {meta['checked_fda']}. Company calendar last updated {meta['checked_events']}. Downloaded files are snapshots. [Open the current evidence index]({link(meta['index'], 'github')}) or [compare Pro alerts and team access]({link(meta['pro'], 'github')}).

The planner joins the public schedule and company calendar by talk URL, then links filings by evidence URL. Only announced talks and events already covered by the index appear. A zero means no match here. The timing shown is the announced window, never a forecast of the result."""
