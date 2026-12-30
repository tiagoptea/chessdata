"""Download all Chess.com games for one player into data/games.csv."""
import csv
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = "tizdavoltas"
HEADERS = {"User-Agent": f"chess-analysis (Chess.com user: {USERNAME})"}
FIELDS = ["url", "end_time_utc", "time_class", "time_control", "rules", "rated",
          "colour", "my_rating", "opponent", "opponent_rating",
          "my_result", "opponent_result", "opening_url"]


def get_json(url, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except OSError:
            if attempt == attempts:
                raise
            time.sleep(10 * attempt)


def to_row(game):
    colour = "white" if game["white"]["username"].lower() == USERNAME else "black"
    me = game[colour]
    opponent = game["black" if colour == "white" else "white"]
    ended = datetime.fromtimestamp(game["end_time"], timezone.utc)
    return {
        "url": game["url"],
        "end_time_utc": ended.strftime("%Y-%m-%d %H:%M:%S"),
        "time_class": game.get("time_class"),
        "time_control": game.get("time_control"),
        "rules": game.get("rules"),
        "rated": game.get("rated"),
        "colour": colour,
        "my_rating": me.get("rating"),
        "opponent": opponent.get("username"),
        "opponent_rating": opponent.get("rating"),
        "my_result": me.get("result"),
        "opponent_result": opponent.get("result"),
        "opening_url": game.get("eco", ""),
    }


def main():
    base = f"https://api.chess.com/pub/player/{USERNAME}/games/archives"
    rows = []
    for month_url in get_json(base)["archives"]:
        rows += [to_row(game) for game in get_json(month_url)["games"]]
    if not rows:
        raise SystemExit("No games returned; keeping the existing data.")
    rows.sort(key=lambda row: row["end_time_utc"])

    data = Path("data")
    data.mkdir(exist_ok=True)
    with open(data / "games.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (data / "last_updated.txt").write_text(now + "\n")
    print(f"Saved {len(rows)} games")


if __name__ == "__main__":
    main()
