"""Check whether the websites listed in sites.txt are up.

Usage:
    python check.py           # print a table
    python check.py --json    # print JSON

Every run is also added to a history file (results/history.json).

Settings (environment variables):
    TIMEOUT        seconds to wait for each site (default: 5)
    SITES_FILE     file with the list of URLs    (default: sites.txt)
    RESULTS_FILE   file where history is saved   (default: results/history.json)

Exit codes: 0 = all sites up, 1 = at least one site down,
2 = the script could not run (sites file missing or empty).
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone

import requests

DEFAULT_TIMEOUT = 5


def warn(message):
    """Print a warning to stderr so it never mixes with --json output."""
    print(f"Warning: {message}", file=sys.stderr)


def get_timeout():
    """Read TIMEOUT from the environment, using the default if it is invalid."""
    value = os.environ.get("TIMEOUT", "")
    if not value:
        return DEFAULT_TIMEOUT
    try:
        timeout = float(value)
    except ValueError:
        timeout = 0
    if not 0 < timeout <= 3600:
        warn(f"TIMEOUT={value!r} is not valid, using {DEFAULT_TIMEOUT} seconds.")
        return DEFAULT_TIMEOUT
    return timeout


SITES_FILE = os.environ.get("SITES_FILE") or "sites.txt"
RESULTS_FILE = os.environ.get("RESULTS_FILE") or "results/history.json"


def load_sites(path):
    """Return the URLs in the file, skipping blank lines and # comments."""
    sites = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line and not line.startswith("#"):
                sites.append(line)
    return sites


def check_site(url, timeout):
    """Fetch one URL and return a dictionary describing the result."""
    start = time.perf_counter()
    try:
        response = requests.get(url, timeout=timeout)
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


def load_history(path):
    """Return the saved history, or an empty list if there is none.

    A corrupted file is renamed, not deleted, so nothing is lost.
    """
    try:
        with open(path, encoding="utf-8") as file:
            history = json.load(file)
        if isinstance(history, list):
            return history
    except FileNotFoundError:
        return []
    except ValueError:
        pass  # Not valid JSON: handled below.

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup = f"{path}.corrupt-{stamp}"
    os.replace(path, backup)
    warn(f"{path} was corrupted. Moved it to {backup} and started a new history.")
    return []


def save_results(path, results):
    """Add this run's results to the end of the history file."""
    checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    history = load_history(path)
    for result in results:
        history.append({"time": checked_at, **result})

    # Write to a temporary file first, so stopping the script halfway
    # cannot leave a half-written history file behind.
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)
    os.replace(temp_path, path)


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

    timeout = get_timeout()
    results = [check_site(url, timeout) for url in sites]

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print_table(results)

    try:
        save_results(RESULTS_FILE, results)
    except OSError as exc:
        warn(f"could not save results: {exc}")

    any_down = any(r["status"] == "DOWN" for r in results)
    return 1 if any_down else 0


if __name__ == "__main__":
    sys.exit(main())
