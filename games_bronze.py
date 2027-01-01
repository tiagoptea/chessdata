"""Append all raw monthly files into one CSV, keeping every field."""
import csv
import json
from pathlib import Path


def flatten(record, prefix=""):
    """Turn nested fields into columns, e.g. white.rating -> white_rating."""
    row = {}
    for key, value in record.items():
        name = prefix + key
        if isinstance(value, dict):
            row.update(flatten(value, name + "_"))
        elif isinstance(value, list):
            row[name] = json.dumps(value)
        else:
            row[name] = value
    return row


def main():
    rows = []
    for path in sorted(Path("data/raw").glob("*.json")):
        for game in json.loads(path.read_bytes())["games"]:
            rows.append({"source_file": path.name, **flatten(game)})
    if not rows:
        raise SystemExit("No games found in data/raw.")

    # Not every game has every field, so collect the columns from all rows.
    columns = list(dict.fromkeys(key for row in rows for key in row))

    tables = Path("data/tables")
    tables.mkdir(parents=True, exist_ok=True)
    with open(tables / "raw_games.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} games, {len(columns)} columns")


if __name__ == "__main__":
    main()
