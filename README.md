# Uptime Checker

A small Python script that reads a list of websites, checks each one, and prints whether it is up along with its status code and response time. Every run is saved to a history file, and the checker can run in Docker.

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

## Run with Docker

Build the image:

```bash
docker build -t uptimewatch .
```

Run it. The volume (`-v`) saves the history to the `results` folder on your machine:

```bash
docker run --rm -v ./results:/app/results uptimewatch
```

On Windows PowerShell, use `${PWD}/results` if `./results` does not work.

Change the timeout without rebuilding:

```bash
docker run --rm -e TIMEOUT=2 -v ./results:/app/results uptimewatch
```

Use your own `sites.txt` without rebuilding:

```bash
docker run --rm -v ./sites.txt:/app/sites.txt:ro -v ./results:/app/results uptimewatch
```

## Settings

| Environment variable | Default | Meaning |
| --- | --- | --- |
| `TIMEOUT` | `5` | Seconds to wait for each site |
| `SITES_FILE` | `sites.txt` | File with the list of URLs |
| `RESULTS_FILE` | `results/history.json` | File where history is saved |

## Results file

Each run adds one entry per site to `results/history.json`. Times are in UTC.

```json
[
  {
    "time": "2027-01-02T14:38:05+00:00",
    "url": "https://www.python.org",
    "status": "UP",
    "status_code": 200,
    "time_ms": 490,
    "error": null
  },
  {
    "time": "2027-01-02T14:38:05+00:00",
    "url": "https://my-fake-site.invalid",
    "status": "DOWN",
    "status_code": null,
    "time_ms": 1,
    "error": "ConnectionError"
  }
]
```

If the file is missing, it is created. If it is corrupted, it is renamed to `history.json.corrupt-<time>` and a new history is started.

## Output

![Example output](screenshot.png)

## Exit codes

- `0`: all sites are up
- `1`: at least one site is down (status 400 or higher, or the request failed)
- `2`: the sites file is missing or empty
