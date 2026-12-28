"""Write the schedule of the J.P. Morgan Healthcare Conference 2027 into this repository.

Reads the open feed of NewScience (or a saved copy of it), then writes data/jpm-2027-schedule.csv,
data/jpm-2027-schedule.json, data/jpm-2027-schedule.ics and the tables in README.md.
Install requirements.txt in a virtual environment before the first run.

    python update.py                      read the live feed
    python update.py feed.json file.ics catalysts.json fda-decisions.json   read saved copies
"""
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import urllib.request
from urllib.parse import urljoin, urlsplit

from planner import link, publish

FEED = "https://newscience.ac/api/v1/conferences/jpm-healthcare-2027"
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
FIELDS = ["day", "time_pt", "starts_at", "company", "ticker", "listing", "does", "format", "speaker", "webcast", "quote", "source_url", "announced_on", "url"]
START, END = "<!-- schedule:start -->", "<!-- schedule:end -->"


def read(url, saved):
    if len(sys.argv) > saved:
        return pathlib.Path(sys.argv[saved]).read_bytes()
    ask = urllib.request.Request(url, headers={"User-Agent": "jpm-schedule-repo/1.0"})
    with urllib.request.urlopen(ask, timeout=60) as answer:
        return answer.read()


def cell(value):
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


def clock(row):
    if not row.get("time_pt"):
        return "not announced"
    at = dt.datetime.strptime(row["time_pt"], "%H:%M")
    # San Francisco and New York are three hours apart all January.
    return " / ".join(f"{t:%I:%M %p}".lstrip("0") + zone for t, zone in ((at, " PT"), (at + dt.timedelta(hours=3), " ET")))


def table(rows, groups=()):
    """Linked times open only the talks that start together, using the feed's own selection."""
    choices = {}
    for group in groups:
        agenda = group.get("jpm_agenda")
        if not agenda:
            continue
        target = urlsplit(agenda["url"])
        if (target.scheme, target.netloc) != ("https", urlsplit(FEED).netloc):
            raise ValueError("Unexpected agenda origin")
        choices[group["starts_at"]] = link(agenda["url"], "github")
    linked = any(r.get("starts_at") in choices for r in rows)
    out = ["| Time | Company | What it does | Speaker | Source |", "|---|---|---|---|---|"]
    for row in rows:
        ticker = row.get("ticker") or row.get("listing")
        name = f"[{cell(row['company'])}]({row['url']})" + (f" ({ticker})" if ticker and ticker != row["company"] else "")
        at = clock(row)
        if row.get("starts_at") in choices:
            at = f"[{at}]({choices[row['starts_at']]})"
        out.append(f"| {at} | {name} | {cell(row['does'])} | {cell(row.get('speaker'))} | [announcement]({row['source_url']}) |")
    if linked:
        out[:0] = ["A linked time means two or more talks start together. Open it to choose which to attend, share your plan or save it to your calendar. No account needed.", ""]
    return "\n".join(out)


def main():
    feed = json.loads(read(FEED, 1))
    rows = feed["presenters"]
    if len(rows) < 50 or not all(row.get("day") and row.get("company") and row.get("source_url") for row in rows):
        sys.exit("The feed looks incomplete, so nothing was written.")
    rows.sort(key=lambda row: (row["day"], row.get("time_pt") or "99", row["company"].lower()))

    DATA.mkdir(exist_ok=True)
    sheet = io.StringIO()
    writer = csv.DictWriter(sheet, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (DATA / "jpm-2027-schedule.csv").write_text(sheet.getvalue(), encoding="utf-8")
    (DATA / "jpm-2027-schedule.json").write_text(json.dumps(feed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA / "jpm-2027-schedule.ics").write_bytes(read(FEED + "?format=ics", 2))

    read_on = dt.date.fromisoformat(feed["read_on"])
    timed = sum(bool(row.get("time_pt")) for row in rows)
    parts = [f"**{len(rows)} companies have confirmed a presentation date. {timed} have also announced a start time.** Last checked on {read_on:%B} {read_on.day}, {read_on.year}."]
    for day in feed["conference"]["days"]:
        of_day = [row for row in rows if row["day"] == day]
        if of_day:
            d = dt.date.fromisoformat(day)
            parts.append(f"### {d:%A}, {d:%B} {d.day}\n\n{table(of_day, feed.get('same_start', []))}")
    readme = HERE / "README.md"
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START)[0], text.split(END)[1]
    # Once the conference starts the public calendar drops past talks. Keep the final
    # pre-conference join intact while continuing to update the standalone schedule.
    if dt.datetime.now(dt.timezone.utc).date().isoformat() <= min(feed["conference"]["days"]):
        events = json.loads(read(urljoin(FEED,"/api/v1/catalysts"), 3))
        filings = json.loads(read(urljoin(FEED,"/api/v1/fda-decisions"), 4))
        planner = publish(feed, events, filings)
        head = head.split("<!-- planner:start -->")[0] + "<!-- planner:start -->\n" + planner + "\n<!-- planner:end -->\n\n"
    readme.write_text(head + START + "\n" + "\n\n".join(parts) + "\n" + END + rest, encoding="utf-8")
    print(len(rows), "slots written")


if __name__ == "__main__":
    main()
