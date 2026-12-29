"""Write the events around the J.P. Morgan Healthcare Conference 2027 into this repository.

Receptions, breakfasts, dinners and company showcases of January 9 to 16, 2027, each as its host's own page describes it.
Python 3.9 or newer, no packages.

    python events.py                         reads the open feed of NewScience and writes data/jpm-week-2027-events.csv, .json and .ics
    GITHUB_TOKEN=... python events.py        writes the release "events" from those files (what the daily workflow does last)
"""
import datetime as dt
import json
import os
import pathlib
import re
import urllib.request

FEED = "https://newscience.ac/api/v1/jpm-week-events"
PAGE = "https://newscience.ac/jpm-healthcare-conference-2027/events"
API = f"https://api.github.com/repos/{os.environ.get('GITHUB_REPOSITORY', 'founden-bot/jpm-healthcare-conference-2027')}/releases"
DATA = pathlib.Path(__file__).resolve().parent / "data"
NAME = "jpm-week-2027-events"
ENTRY = {"open": "sign up with the host", "request": "ask for a place", "ticket": "ticket", "invitation": "by invitation"}


def read(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "jpm-schedule-repo/1.0"}), timeout=60) as answer:
        return answer.read()


def files():
    feed = json.loads(read(FEED))
    if len(feed["events"]) < 50 or not all(e.get("name") and e.get("date") and e.get("host_page") for e in feed["events"]):
        raise SystemExit("The feed looks incomplete, so nothing was written.")
    DATA.mkdir(exist_ok=True)
    (DATA / f"{NAME}.json").write_text(json.dumps(feed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for kind in ("csv", "ics"):
        (DATA / f"{NAME}.{kind}").write_bytes(read(f"{FEED}?format={kind}"))
    print(len(feed["events"]), "events written")
    write_comparison(feed)


def cell(value):
    return re.sub(r"\s+", " ", str(value or "")).replace("|", "\\|").strip()


def clock(e):
    say = lambda t: f"{dt.datetime.strptime(t, '%H:%M'):%I:%M %p}".lstrip("0")
    return "" if not e.get("start") else say(e["start"]) + (f" to {say(e['end'])}" if e.get("end") else "")


def way_in(e):
    if e.get("state"):
        return e["state"]
    way = ENTRY.get(e.get("entry"), "see the host's page")
    return f"{way}, {e['price']}" if e.get("price") else way


CLASH_FILE = "jpm-2027-side-event-talks.md"
CLASH_PAGE = "https://github.com/founden-bot/jpm-healthcare-conference-2027/blob/main/data/" + CLASH_FILE


def planner_link(url, source):
    from urllib.parse import urlsplit, urlunsplit
    u = urlsplit(url)
    if (u.scheme, u.netloc) != ("https", "newscience.ac"):
        raise ValueError("Unexpected planner origin")
    query = "utm_source=github&utm_medium=dataset&utm_campaign=jpm2027_coverage&utm_content=" + source
    return urlunsplit(u._replace(query=(u.query + "&" if u.query else "") + query))


def event_starts(schedule, week):
    """Match announced starts inside single timed events, in local minutes. No inferred talk duration."""
    days = schedule["conference"]["days"]
    rows = [e for e in week["events"] if e["date"] in days and not e.get("end_date") and e.get("start") and e.get("end")]
    talks = [p for p in schedule["presenters"] if p.get("time_pt")]
    selections = []
    for e in rows:
        day = dt.date.fromisoformat(e["date"])
        start = dt.datetime.combine(day, dt.time.fromisoformat(e["start"]))
        end = dt.datetime.combine(day, dt.time.fromisoformat(e["end"]))
        if end < start:
            end += dt.timedelta(days=1)
        if end == start:
            continue
        during = [p for p in talks if start <= dt.datetime.combine(dt.date.fromisoformat(p["day"]), dt.time.fromisoformat(p["time_pt"])) < end]
        selections.append((e, during))
    return sorted(selections, key=lambda x: (x[0]["date"], x[0]["start"], x[0]["name"]))


def comparison(schedule, week):
    rows = event_starts(schedule, week)
    talks = schedule["presenters"]
    timed = sum(bool(p.get("time_pt")) for p in talks)
    hit = sum(bool(group) for _, group in rows)
    mixed = all(x.get("agenda_code") for x in week["events"])
    if not rows or not timed:
        raise ValueError("No timed meetings or talks")
    out = ["# Which company talks start during your JPM side event?", "",
           f"**{hit} of {len(rows)} timed side events include the start of at least one company talk.** "
           "Find your event below. Its name opens the host and entry details. "
           + ("The agenda opens the event and those talks together. " if mixed else "The talk count opens an editable schedule for a colleague to cover. ")
           + "Keep the ones you want, then copy your link or download the calendar free. Each host decides who can attend.", "",
           f"Times are Pacific. Company schedule checked {schedule['read_on']}, side events checked {week['read_on']}. "
           f"We compared {timed} of {len(talks)} talks and {len(rows)} of {len(week['events'])} side events. "
           "We included only events starting January 11 to 14 with both times and no separate end date. A talk starting at the event’s opening counts. "
           "One starting at its close or already underway does not. Allow extra time to change venues. Companies may still announce new talks.", "",
           "[Look up FDA decisions and expected trial results by company](" + planner_link("https://newscience.ac/biotech-catalyst-calendar", "week_index") + "). "
           "The briefing PDF for your selected companies comes with Researcher Pro. Try it for 21 days without a card. Access ends unless you choose to pay $49 a month.", ""]
    for day in schedule["conference"]["days"]:
        d = dt.date.fromisoformat(day)
        out += [f"## {d:%A}, January {d.day}", "", "| Pacific time | Side event | Entry | Agenda |", "|---|---|---|---|"]
        for e, matches in rows:
            if e["date"] != day:
                continue
            n = len(matches)
            label = f"{n} talk" + ("" if n == 1 else "s")
            if mixed:
                label = "Event + " + label if n else "Event only"
            codes = ([e["agenda_code"]] if mixed else []) + [p["agenda_code"] for p in matches]
            if any(not re.fullmatch(r"[a-zA-Z0-9_-]{7}", c) for c in codes) or len(set(codes)) != len(codes):
                raise ValueError("Invalid agenda selection")
            if 0 < len(codes) <= 50:
                href = planner_link(schedule["page"] + "?agenda=" + ".".join(codes) + "#schedule", "side_plan")
                choice = f"[{label}]({href})"
            elif not codes:
                choice = "No starts"
            else:
                choice = f"[{n} starts, see full day]({planner_link(schedule['page'], 'all_talks')})"
            event = planner_link(e["page"], "side_event")
            out.append(f"| {clock(e)} | [{cell(e['name'])}]({event}) | {cell(way_in(e))} | {choice} |")
        out.append("")
    out += ["[All talks and company sources](../README.md) · [All side events and their sources](" + planner_link(PAGE, "events") + ") · [By fund or field](../coverage-2026-12-28.md)", "",
            "NewScience is independent of J.P. Morgan. Adding a talk to your calendar does not reserve a place.", ""]
    return "\n".join(out)


def write_comparison(week):
    latest = DATA / "jpm-2027-schedule.json"
    if not latest.is_file():
        return
    schedule = json.loads(latest.read_text(encoding="utf-8"))
    if not all(p.get("agenda_code") for p in schedule["presenters"]):
        return
    (DATA / CLASH_FILE).write_text(comparison(schedule, week), encoding="utf-8")


def page(feed):
    events, read_on = feed["events"], dt.date.fromisoformat(feed["read_on"])
    can = [e for e in events if e.get("entry") in ("open", "request", "ticket") and not e.get("state")]
    free = [e for e in can if e.get("price") == "free"]
    out = [f"**{len(events)} receptions, breakfasts, dinners and showcases around the 45th J.P. Morgan Healthcare Conference** in San Francisco. "
           f"{len(can)} of them still take sign-ups and {len(free)} of those are free. Each stands here as its host's own page describes it, last read on "
           f"{read_on:%B} {read_on.day}, {read_on.year}. All times are San Francisco time.", "",
           f"[Search them by day, host and what is still open]({PAGE}) · [calendar file]({FEED}?format=ics) · [CSV]({FEED}?format=csv)", ""]
    out += [f"[Which talks start during your side event? Open an agenda to split coverage with a colleague.]({CLASH_PAGE})", ""]
    for day in sorted({e["date"] for e in events}):
        d = dt.date.fromisoformat(day)
        out += [f"### {d:%A}, {d:%B} {d.day}", "", "| Time | Event | Host | How to get in | Host's page |", "|---|---|---|---|---|"]
        for e in sorted((e for e in events if e["date"] == day), key=lambda e: (e.get("start") or "99", e["name"].lower())):
            out.append(f"| {clock(e)} | [{cell(e['name'])}]({e['page']}) | {cell(e['host'])} | {cell(way_in(e))} | [open]({e['host_page']}) |")
        out.append("")
    out += ["The list does not hold every event of the week: many are private, and more are announced every day until the conference. "
            "Which company speaks when inside the conference: [the schedule](https://newscience.ac/jpm-healthcare-conference-2027).", "",
            "Refreshed every morning. Data: CC BY 4.0. Not affiliated with J.P. Morgan. The hosts decide who gets in."]
    return "\n".join(out)


def github(method, url, body=None):
    ask = urllib.request.Request(url, json.dumps(body).encode() if body else None, method=method, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(ask, timeout=60) as answer:
        return json.load(answer)


def release():
    body = page(json.loads((DATA / f"{NAME}.json").read_text(encoding="utf-8")))
    title = "JPM Week 2027 events: receptions, breakfasts and dinners you can still join"
    old = next((r for r in github("GET", API + "?per_page=100") if r["tag_name"] == "events"), None)
    plain = lambda text: re.sub(r"\s+", " ", text or "")
    if old and old["name"] == title and plain(old["body"]) == plain(body):
        return print("the same already")
    sent = {"tag_name": "events", "name": title, "body": body, "make_latest": "false"}
    done = github("PATCH", f"{API}/{old['id']}", sent) if old else github("POST", API, {**sent, "target_commitish": "main"})
    print(done["html_url"])


if __name__ == "__main__":
    release() if "GITHUB_TOKEN" in os.environ else files()
