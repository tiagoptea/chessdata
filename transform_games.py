"""Build data/tables/games.csv from the raw files. Never edits the raw data."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

USERNAME = "tizdavoltas"
FIELDS = ["url", "end_time_utc", "time_class", "time_control", "rules", "rated",
          "colour", "my_rating", "opponent", "opponent_rating",
          "my_result", "opponent_result", "opening_url", "pgn"]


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
        "pgn": game.get("pgn", ""),
    }


def main():
    rows = []
    for path in sorted(Path("data/raw").glob("*.json")):
        games = json.loads(path.read_bytes())["games"]
        rows += [to_row(game) for game in games]
    rows.sort(key=lambda row: row["end_time_utc"])

    tables = Path("data/tables")
    tables.mkdir(parents=True, exist_ok=True)
    with open(tables / "games.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} games")


if __name__ == "__main__":
    main()
