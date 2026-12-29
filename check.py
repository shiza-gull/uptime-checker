"""Check whether the websites listed in sites.txt are up.

Usage:
    python check.py           # print a table
    python check.py --json    # print JSON

Exit codes: 0 = all sites up, 1 = at least one site down,
2 = the script could not run (sites.txt missing or empty).
"""

import argparse
import json
import sys
import time

import requests

SITES_FILE = "sites.txt"
TIMEOUT_SECONDS = 5


def load_sites(path):
    """Return the URLs in the file, skipping blank lines and # comments."""
    sites = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line and not line.startswith("#"):
                sites.append(line)
    return sites


def check_site(url):
    """Fetch one URL and return a dictionary describing the result."""
    start = time.perf_counter()
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
        status_code = response.status_code
        is_up = status_code < 400
        error = None
    except requests.exceptions.RequestException as exc:
        # Connection errors, timeouts and invalid URLs all end up here.
        status_code = None
        is_up = False
        error = type(exc).__name__
    time_ms = round((time.perf_counter() - start) * 1000)

    return {
        "url": url,
        "status": "UP" if is_up else "DOWN",
        "status_code": status_code,
        "time_ms": time_ms,
        "error": error,
    }


def print_table(results):
    """Print the results as aligned columns."""
    width = max(len("SITE"), max(len(r["url"]) for r in results))
    print(f"{'SITE':<{width}}  {'STATUS':<6}  {'CODE':>4}  {'TIME (ms)':>9}  ERROR")
    print("-" * (width + 45))
    for r in results:
        code = r["status_code"] or "-"
        error = r["error"] or ""
        row = f"{r['url']:<{width}}  {r['status']:<6}  {code:>4}  {r['time_ms']:>9}  {error}"
        print(row.rstrip())


def main():
    parser = argparse.ArgumentParser(description="Check whether websites are up.")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    try:
        sites = load_sites(SITES_FILE)
    except FileNotFoundError:
        print(f"Error: {SITES_FILE} not found.", file=sys.stderr)
        return 2
    if not sites:
        print(f"Error: {SITES_FILE} has no URLs in it.", file=sys.stderr)
        return 2

    results = [check_site(url) for url in sites]

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print_table(results)

    any_down = any(r["status"] == "DOWN" for r in results)
    return 1 if any_down else 0


if __name__ == "__main__":
    sys.exit(main())
