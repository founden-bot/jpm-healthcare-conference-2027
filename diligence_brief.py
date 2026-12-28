#!/usr/bin/env python3
"""Compare 3 to 15 competing biotech companies, tickers, or drugs ahead of JPM 2027.

Examples:
    python3 diligence_brief.py --tickers VRTX,SRPT,GILD,REGN,NVS,SNY,TAK,BIIB
    python3 diligence_brief.py --slate jpm-2027-big-pharma-pipeline-delays --format xlsx --out jpm-big-pharma.xlsx
    python3 diligence_brief.py --programs rly-4008-lirafugratinib --format xlsx --out rly-4008-sample.xlsx
    python3 diligence_brief.py --programs rly-4008-lirafugratinib,tak-279-zasocitinib --format markdown

Preview JSON is public and requires no key (with live ClinicalTrials.gov v2 verification).
Downloading a multi-entity Excel (.xlsx), CSV, PDF, Markdown, or JSON packet uses a
Researcher Pro or Institutional API key (NEWSCIENCE_API_KEY). The single-drug sample
(rly-4008-lirafugratinib) downloads free in all formats without a key.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

BASE = "https://newscience.ac/api/v1/diligence-brief"


def main():
    parser = argparse.ArgumentParser(description="Compare 3 to 15 biotech peers or pull a sourced JPM 2027 brief from NewScience.")
    parser.add_argument("--tickers", default="", help="Comma-separated stock tickers, company names, drug codes, or NCT IDs (up to 15)")
    parser.add_argument("--slate", default="", help="Curated JPM 2027 peer slate slug (e.g. jpm-2027-big-pharma-pipeline-delays)")
    parser.add_argument("--programs", default="", help="Comma-separated drug program slugs (e.g. rly-4008-lirafugratinib,tak-279-zasocitinib)")
    parser.add_argument("--companies", default="", help="Comma-separated biotech or JPM 2027 presenter slugs (e.g. vertex-pharmaceuticals,sarepta-therapeutics)")
    parser.add_argument("--format", choices=["preview", "json", "xlsx", "csv", "markdown", "pdf"], default="preview", help="Output mode (default: public JSON preview)")
    parser.add_argument("--no-live", action="store_true", help="Skip live ClinicalTrials.gov API v2 verification and use daily snapshot")
    parser.add_argument("--out", default="", help="Output file path (required for xlsx and pdf)")
    args = parser.parse_args()

    params = {}
    if args.tickers.strip():
        params["tickers"] = args.tickers.strip()
    if args.slate.strip():
        params["slate"] = args.slate.strip()
    if args.programs.strip():
        params["programs"] = args.programs.strip()
    if args.companies.strip():
        params["companies"] = args.companies.strip()
    if not params:
        parser.error("Provide --tickers, --slate, --programs, or --companies.")

    if args.no_live:
        params["live"] = "0"
    if args.format == "preview":
        params["preview"] = "1"
    else:
        params["format"] = args.format

    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    headers = {"User-Agent": "newscience-diligence-brief-cli/2.0"}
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
    elif args.format in ("pdf", "xlsx"):
        parser.error(f"Pass --out <file.{args.format}> when using --format {args.format}.")
    elif args.format in ("preview", "json"):
        print(json.dumps(json.loads(payload.decode("utf-8")), indent=2))
    else:
        print(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
