"""Write one release per conference day: who speaks when at the J.P. Morgan Healthcare Conference 2027.

Reads data/jpm-2027-schedule.json, which update.py wrote just before. Python 3.9 or newer, no packages.

    python days.py                          prints the pages
    GITHUB_TOKEN=... python days.py         writes them (what the daily workflow does)
"""
import datetime as dt
import json
import os
import pathlib
import re
import urllib.request

from update import table

API = f"https://api.github.com/repos/{os.environ.get('GITHUB_REPOSITORY', 'founden-bot/jpm-healthcare-conference-2027')}/releases"
SITE = "https://newscience.ac"


def github(method, url, body=None):
    ask = urllib.request.Request(url, json.dumps(body).encode() if body else None, method=method, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(ask, timeout=60) as answer:
        return json.load(answer)


def main():
    feed = json.loads((pathlib.Path(__file__).resolve().parent / "data" / "jpm-2027-schedule.json").read_text(encoding="utf-8"))
    read_on = dt.date.fromisoformat(feed["read_on"])
    write = "GITHUB_TOKEN" in os.environ
    there = {r["tag_name"]: r for r in github("GET", API + "?per_page=100")} if write else {}
    for day in feed["conference"]["days"]:
        rows = sorted((r for r in feed["presenters"] if r["day"] == day), key=lambda r: (r.get("time_pt") or "99", r["company"].lower()))
        if not rows:
            continue
        d = dt.date.fromisoformat(day)
        label = f"{d:%A}, {d:%B} {d.day}, {d.year}"
        title = f"JPM Healthcare Conference 2027, {d:%A} {d:%B} {d.day}: who presents when"
        body = "\n".join([
            f"**{len(rows)} companies have announced that they present on {label}** at the 45th Annual J.P. Morgan Healthcare Conference in San Francisco, "
            f"by their own announcements, last read on {read_on:%B} {read_on.day}, {read_on.year}. J.P. Morgan itself publishes no open schedule, so a company "
            "that has not announced its time is not here yet.", "", table(rows), "",
            f"All four days, each company's webcast and what it has coming next: [{SITE[8:]}/jpm-healthcare-conference-2027]({SITE}/jpm-healthcare-conference-2027). "
            f"To see only your own companies, [paste your tickers]({SITE}/biotech-watchlist).", "",
            "Refreshed every morning. Data: CC BY 4.0. Not affiliated with J.P. Morgan. This is not investment advice."])
        if not write:
            print(f"# {title}\n\n{body[:1800]}\n\n")
            continue
        tag = f"{d:%A}-{d:%B}-{d.day}".lower()
        old = there.get(tag)
        plain = lambda text: re.sub(r"\s+", " ", text or "")
        if old and old["name"] == title and plain(old["body"]) == plain(body):
            print(tag, "the same already")
            continue
        sent = {"tag_name": tag, "name": title, "body": body, "make_latest": "false"}
        done = github("PATCH", f"{API}/{old['id']}", sent) if old else github("POST", API, {**sent, "target_commitish": "main"})
        print(tag, done["html_url"])


if __name__ == "__main__":
    main()
