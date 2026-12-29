"""Write the release that lists the presenters by disease: who tests a drug for what at the J.P. Morgan Healthcare Conference 2027.

Reads data/jpm-2027-schedule.json, which update.py wrote just before (each presenter's drugs_in_trials). Writing it needs the packages of requirements.txt, as days.py does.

    python diseases.py                      prints the page
    GITHUB_TOKEN=... python diseases.py     writes it (what the daily workflow does)
"""
import datetime as dt
import json
import os
import pathlib

SITE = "https://newscience.ac"
PAGE = f"{SITE}/jpm-healthcare-conference-2027/by-disease"
REPO = "https://github.com/founden-bot/jpm-healthcare-conference-2027"
TAG = "by-disease"
LEAST = 2  # a disease that one presenter alone tests drugs for stands on the site


def when(p):
    """Tue 9:00 AM, or the day alone while the company has announced no start."""
    day = f"{dt.date.fromisoformat(p['day']):%a}"
    if not p.get("time_pt"):
        return day
    hour, minute = map(int, p["time_pt"].split(":"))
    return f"{day} {hour % 12 or 12}:{minute:02d} {'AM' if hour < 12 else 'PM'}"


def main():
    feed = json.loads((pathlib.Path(__file__).resolve().parent / "data" / "jpm-2027-schedule.json").read_text(encoding="utf-8"))
    read_on = dt.date.fromisoformat(feed["read_on"])
    by = {}
    for p in feed["presenters"]:
        for d in p.get("drugs_in_trials") or []:
            by.setdefault(d["id"], (d["disease"], []))[1].append((d["drugs"], p))
    if not by:
        return print("the schedule carries no diseases today: the page stays as it is")
    testing = {p["slug"] for _, at in by.values() for _, p in at}
    shown = sorted(((i, name, sorted(at, key=lambda a: (-a[0], a[1]["company"].lower()))) for i, (name, at) in by.items() if len(at) >= LEAST),
                   key=lambda d: (-len(d[2]), d[1].lower()))
    lines = [
        f"**{len(testing)} of the {len(feed['presenters'])} companies with a confirmed slot at the J.P. Morgan Healthcare Conference (San Francisco, January 11 to 14, 2027) test drugs in people. "
        f"Here they are by disease, with the number of drugs and the start of the talk.** Checked on {read_on:%B} {read_on.day}, {read_on.year}. Times are San Francisco (PT).", "",
        "Most presenters by disease: " + ", ".join(f"{name} ({len(at)})" for _, name, at in shown[:8]) + ".", "",
        f"Choose a disease to see the drugs, their phases and their trials. By field, on one page: **[{PAGE[8:]}]({PAGE})**", ""]
    for i, name, at in shown:
        lines.append(f"- **[{name[0].upper() + name[1:]}]({SITE}/drug-pipeline-database#disease={i}&show=jpm)** ({len(at)}): "
                     + ", ".join(f"{p['company']} {n} ({when(p)})" for n, p in at))
    lines += ["", f"The number behind a name is how many drugs the company tests for the disease in trials it runs itself, read from ClinicalTrials.gov. Companies that have announced no 2027 slot yet are not here; the linked searches do show them. By day and hour: [the whole schedule]({REPO}#readme).", "",
              "Refreshed every morning. Data: CC BY 4.0. Not affiliated with J.P. Morgan. This is not investment advice."]
    body, title = "\n".join(lines), "JPM Healthcare Conference 2027 presenters by disease: who tests drugs for what, and when they speak"
    if "GITHUB_TOKEN" not in os.environ:
        return print(f"# {title}\n\n{body}\n\n{len(body)} characters, {len(shown)} diseases")
    from days import API, github
    old = {r["tag_name"]: r for r in github("GET", API + "?per_page=100")}.get(TAG)
    if old and old["name"] == title and old["body"].split() == body.split():
        return print(TAG, "the same already")
    sent = {"tag_name": TAG, "name": title, "body": body, "make_latest": "false"}
    done = github("PATCH", f"{API}/{old['id']}", sent) if old else github("POST", API, {**sent, "target_commitish": "main"})
    print(TAG, done["html_url"])


if __name__ == "__main__":
    main()
