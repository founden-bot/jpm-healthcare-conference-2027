#!/usr/bin/env python3
"""Assemble a sourced clinical-evidence diligence brief from NewScience.

Examples:
    python3 diligence_brief.py --programs rly-4008-lirafugratinib,tak-279-zasocitinib
    python3 diligence_brief.py --programs rly-4008-lirafugratinib --companies vertex --format pdf --out brief.pdf
    python3 diligence_brief.py --programs rly-4008-lirafugratinib --format markdown

Preview JSON is public and requires no key. Downloading a multi-entity PDF, Markdown, or JSON
brief uses a Researcher Pro or Institutional API key (NEWSCIENCE_API_KEY). The single-drug sample
(rly-4008-lirafugratinib) downloads free in PDF, Markdown, and JSON without a key.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

BASE = "https://newscience.ac/api/v1/diligence-brief"


def main():
    parser = argparse.ArgumentParser(description="Pull a sourced clinical-evidence brief from NewScience.")
    parser.add_argument("--programs", default="", help="Comma-separated drug program slugs (e.g. rly-4008-lirafugratinib,tak-279-zasocitinib)")
    parser.add_argument("--companies", default="", help="Comma-separated biotech or JPM 2027 presenter slugs (e.g. vertex,sarepta-therapeutics)")
    parser.add_argument("--format", choices=["preview", "json", "markdown", "pdf"], default="preview", help="Output mode (default: public JSON preview)")
    parser.add_argument("--out", default="", help="Output file path (required for pdf)")
    args = parser.parse_args()

    params = {}
    if args.programs.strip():
        params["programs"] = args.programs.strip()
    if args.companies.strip():
        params["companies"] = args.companies.strip()
    if not params:
        parser.error("Provide at least one slug via --programs or --companies.")

    if args.format == "preview":
        params["preview"] = "1"
    else:
        params["format"] = args.format

    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    headers = {"User-Agent": "newscience-diligence-brief-cli/1.0"}
    api_key = os.environ.get("NEWSCIENCE_API_KEY", "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        sys.stderr.write(f"HTTP {exc.code}: {body}\n")
        sys.exit(1)

    if args.out:
        with open(args.out, "wb") as f:
            f.write(payload)
        print(f"Saved {len(payload):,} bytes to {args.out}")
    elif args.format == "pdf":
        parser.error("Pass --out <file.pdf> when using --format pdf.")
    elif args.format in ("preview", "json"):
        print(json.dumps(json.loads(payload.decode("utf-8")), indent=2))
    else:
        print(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
