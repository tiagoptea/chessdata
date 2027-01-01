"""Save Chess.com monthly game archives, exactly as received, in data/raw."""
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = "tizdavoltas"
HEADERS = {"User-Agent": f"chess-analysis (Chess.com user: {USERNAME})"}
def download(url, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except OSError:
            if attempt == attempts:
                raise
            time.sleep(10 * attempt)


def main():
    base = f"https://api.chess.com/pub/player/{USERNAME}/games/archives"
    months = json.loads(download(base))["archives"]
    if not months:
        raise SystemExit("No archives returned; nothing changed.")

    raw = Path("data/raw")
    raw.mkdir(parents=True, exist_ok=True)
    for position, url in enumerate(months):
        year, month = url.split("/")[-2:]
        path = raw / f"{year}-{month}.json"
        # Past months are kept; the latest two are downloaded again.
        if path.exists() and position < len(months) - 2:
            continue
        path.write_bytes(download(url))
        print(f"Saved {path}")

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    Path("data/last_updated.txt").write_text(now + "\n")


if __name__ == "__main__":
    main()
