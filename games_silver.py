"""Build data/games_silver.csv from data/games_bronze.csv."""
import csv
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

USERNAME = "tizdavoltas"
LOCAL_TIME = ZoneInfo("Europe/Lisbon")
DRAWS = {"agreed", "repetition", "stalemate", "insufficient",
         "50move", "timevsinsufficient"}
# Ordered by how long a game usually takes, longest first.
TIME_CLASS_RANK = {"daily": 1, "rapid": 2, "blitz": 3, "bullet": 4}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
FIELDS = ["game_index", "end_time", "year", "month", "month_name",
          "week_of_year", "time_class", "time_class_rank", "time_control",
          "rules", "rated", "my_color", "opponent", "my_result",
          "opponent_result", "outcome", "end_reason", "my_rating",
          "opponent_rating", "rating_diff", "my_accuracy",
          "opponent_accuracy", "opening_name", "opening_url", "game_url",
          "uuid"]


def opening_name(url):
    """Readable name from the opening link, without the trailing moves."""
    slug = url.rstrip("/").split("/")[-1]
    return re.split(r"-\d+\.", slug)[0].replace("-", " ")


def to_silver(game):
    mine = "white" if game["white_username"].lower() == USERNAME else "black"
    theirs = "black" if mine == "white" else "white"
    ended = datetime.fromtimestamp(int(game["end_time"]), timezone.utc)
    ended = ended.astimezone(LOCAL_TIME)
    result = game[f"{mine}_result"]
    other_result = game[f"{theirs}_result"]
    if result == "win":
        outcome, reason = "win", other_result
    else:
        outcome, reason = ("draw" if result in DRAWS else "loss"), result
    my_rating = int(game[f"{mine}_rating"])
    opponent_rating = int(game[f"{theirs}_rating"])
    return {
        "end_time": ended.strftime("%Y-%m-%d %H:%M:%S"),
        "year": ended.year,
        "month": ended.month,
        "month_name": MONTHS[ended.month - 1],
        # Same numbering as Excel's WEEKNUM: 1 January is in week 1.
        "week_of_year": int(ended.strftime("%U"))
        + (0 if ended.replace(month=1, day=1).weekday() == 6 else 1),
        "time_class": game["time_class"],
        "time_control": game["time_control"],
        "rules": game["rules"],
        "rated": game["rated"].upper(),
        "my_color": mine,
        "opponent": game[f"{theirs}_username"],
        "my_result": result,
        "opponent_result": other_result,
        "outcome": outcome,
        "end_reason": reason,
        "my_rating": my_rating,
        "opponent_rating": opponent_rating,
        "rating_diff": my_rating - opponent_rating,
        "my_accuracy": game.get(f"accuracies_{mine}", ""),
        "opponent_accuracy": game.get(f"accuracies_{theirs}", ""),
        "opening_name": opening_name(game.get("eco", "")),
        "opening_url": game.get("eco", ""),
        "game_url": game["url"],
        "uuid": game.get("uuid", ""),
    }


def main():
    csv.field_size_limit(10_000_000)
    with open("data/games_bronze.csv", newline="", encoding="utf-8") as f:
        games = sorted(csv.DictReader(f), key=lambda g: int(g["end_time"]))
    rows = [to_silver(game) for game in games]

    for index, row in enumerate(rows, 1):
        row["game_index"] = index
        row["time_class_rank"] = TIME_CLASS_RANK[row["time_class"]]

    with open("data/games_silver.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} games")


if __name__ == "__main__":
    main()
