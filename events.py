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


def page(feed):
    events, read_on = feed["events"], dt.date.fromisoformat(feed["read_on"])
    can = [e for e in events if e.get("entry") in ("open", "request", "ticket") and not e.get("state")]
    free = [e for e in can if e.get("price") == "free"]
    out = [f"**{len(events)} receptions, breakfasts, dinners and showcases around the 45th J.P. Morgan Healthcare Conference** in San Francisco. "
           f"{len(can)} of them still take sign-ups and {len(free)} of those are free. Each stands here as its host's own page describes it, last read on "
           f"{read_on:%B} {read_on.day}, {read_on.year}. All times are San Francisco time.", "",
           f"[Search them by day, host and what is still open]({PAGE}) · [calendar file]({FEED}?format=ics) · [CSV]({FEED}?format=csv)", ""]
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
