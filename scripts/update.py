#!/usr/bin/env python3
"""Convert one day of channel reference prices into the public dataset format.

Input : a channel ``*_full.json`` file with the shape
        ``{"tables": [{"brand": ..., "rows": [[model, variant, year, color,
        price_toman, trend_arrow, ...], ...]}, ...]}``
Output: ``<out-dir>/<date>.json`` and ``<out-dir>/<date>.csv`` in the public
        schema (see ``schema.json``), plus ``latest.json`` / ``latest.csv``
        copies unless ``--no-latest`` is given (use that when backfilling
        older days so ``latest`` keeps pointing at the newest day).

Only the published reference prices are exported: brand, model, variant,
model year, color, price in Toman and the day trend.  When ``--previous``
points at the previous day's public JSON file, the exact day change
(``change_day_toman`` / ``change_day_pct``) is computed by matching cars on
brand + model + variant + year + color; unmatched or ambiguous cars get
``null``.

Standard library only.  Examples:

    python3 scripts/update.py 2026-12-15_full.json --date 2026-12-15 \
        --previous data/cars/2026-12-14.json
    python3 scripts/update.py 2026-12-13_full.json --date 2026-12-13 --no-latest
"""

import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

# Narrow digit ranges only: Persian ۰-۹ (U+06F0–U+06F9) and
# Arabic-Indic ٠-٩ (U+0660–U+0669).  A combined range would swallow letters.
_DIGITS = {}
for _i in range(10):
    _DIGITS[chr(0x06F0 + _i)] = str(_i)
    _DIGITS[chr(0x0660 + _i)] = str(_i)

ARROWS = {"▲": "up", "▼": "down", "—": "flat", "-": "flat", "": "flat"}

COLUMNS = [
    "brand", "model", "variant", "year", "color",
    "price_toman", "trend", "change_day_toman", "change_day_pct",
]


def to_int(value):
    """'۱۴۰۵' -> 1405, 1405 -> 1405, anything else -> None."""
    if isinstance(value, int):
        return value
    text = "".join(_DIGITS.get(ch, ch) for ch in str(value)).strip()
    return int(text) if text.isdigit() else None


def clean_variant(value):
    text = str(value or "").strip()
    if text in ("", "—", "-"):
        return None
    return text.replace("دنده ای", "دنده‌ای")


def identity(car):
    return (car["brand"], car["model"], car["variant"], car["year"], car["color"])


def convert(source):
    """Channel tables -> flat list of public car records."""
    cars = []
    for table in source.get("tables", []):
        brand = str(table.get("brand", "")).strip()
        for row in table.get("rows", []):
            model, variant, year, color, price, arrow = (list(row) + [None] * 6)[:6]
            price = to_int(price)
            if not brand or not model or price is None:
                continue
            cars.append({
                "brand": brand,
                "model": str(model).strip(),
                "variant": clean_variant(variant),
                "year": to_int(year),
                "color": str(color).strip() if color else None,
                "price_toman": price,
                "trend": ARROWS.get(str(arrow or "").strip(), "flat"),
                "change_day_toman": None,
                "change_day_pct": None,
            })
    return cars


def add_day_change(cars, previous_cars):
    """Fill change_day_* by matching against the previous day; derive trend."""
    prev = {}
    ambiguous = set()
    for car in previous_cars:
        key = identity(car)
        if key in prev:
            ambiguous.add(key)
        prev[key] = car["price_toman"]
    seen = {}
    for car in cars:
        key = identity(car)
        seen[key] = seen.get(key, 0) + 1
    for car in cars:
        key = identity(car)
        if key in ambiguous or seen[key] > 1 or key not in prev:
            continue
        change = car["price_toman"] - prev[key]
        car["change_day_toman"] = change
        car["change_day_pct"] = round(change / prev[key] * 100, 2) if prev[key] else None
        car["trend"] = "up" if change > 0 else "down" if change < 0 else "flat"
    return cars


def write_outputs(cars, date, out_dir, latest=True):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "date": date,
        "currency": "toman",
        "publisher": "@BazarKhodroRooz",
        "count": len(cars),
        "cars": cars,
    }
    json_path = out_dir / f"{date}.json"
    csv_path = out_dir / f"{date}.csv"
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        for car in cars:
            writer.writerow({k: ("" if car[k] is None else car[k]) for k in COLUMNS})
    written = [json_path, csv_path]
    if latest:
        for src, name in ((json_path, "latest.json"), (csv_path, "latest.csv")):
            dst = out_dir / name
            shutil.copyfile(src, dst)
            written.append(dst)
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="channel *_full.json file for the day")
    parser.add_argument("--date", required=True, help="dataset date, YYYY-MM-DD")
    parser.add_argument("--out-dir", default="data/cars",
                        help="output directory (default: data/cars)")
    parser.add_argument("--previous",
                        help="previous day's public JSON, for day-change fields")
    parser.add_argument("--no-latest", action="store_true",
                        help="do not overwrite latest.json/latest.csv (backfill)")
    args = parser.parse_args(argv)

    source = json.loads(Path(args.input).read_text(encoding="utf-8"))
    cars = convert(source)
    if not cars:
        print("error: no car rows found in input", file=sys.stderr)
        return 1
    if args.previous:
        previous = json.loads(Path(args.previous).read_text(encoding="utf-8"))
        cars = add_day_change(cars, previous.get("cars", []))
    for path in write_outputs(cars, args.date, args.out_dir,
                              latest=not args.no_latest):
        print(f"wrote {path}")
    print(f"{args.date}: {len(cars)} cars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
