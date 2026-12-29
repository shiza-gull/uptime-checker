# Uptime Checker

A small Python script that reads a list of websites, checks each one, and prints whether it is up along with its status code and response time.

## Install

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python check.py           # table
python check.py --json    # JSON
```

To change which sites are checked, edit `sites.txt` (one URL per line).

## Output

![Example output](screenshot.png)

## Exit codes

- `0`: all sites are up
- `1`: at least one site is down (status 400 or higher, or the request failed)
- `2`: `sites.txt` is missing or empty
