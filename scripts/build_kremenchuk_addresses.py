# -*- coding: utf-8 -*-
"""
Rebuilds data/kremenchuk_addresses.json by combining two sources:

1. The structured CSV export of the Poltavaoblenergo outage schedule
   (kremenchuk_branch_addresses_grouped.csv) — bigger and more current, but
   machine-parsed from raw PDF text, so it silently drops streets whose
   formatting it chokes on (e.g. "Університетська 13 – 49/10", an en-dash
   with no comma, confirmed present in kremenchuk_branch_items.csv's raw
   text but absent from the structured export).
2. data/kremenchuk_addresses_legacy.json — the original hand-transcribed
   list this script used to generate directly. Kept as a fallback precisely
   for the streets the CSV parser drops; already geocoded in production, so
   re-including it costs no new Google Geocoding calls.

Both sources are merged (not one replacing the other) and exact duplicate
(city, street, house_number, cherga, pid_cherga) tuples are dropped. The two
sources sometimes spell the same real street differently (e.g. "Франка" vs
"Івана Франка") — both spellings are kept rather than guessed-merged, since
each still geocodes to the right place independently.

Only "м. Кременчук" CSV rows are kept — the branch's PDF also covers villages
and other towns (Горішні Плавні, Глобине, Кобеляки, ...) that are out of scope
for this city-only map. Rows with no house numbers at all (the PDF names the
street but gives no numbers) are skipped — there is nothing to geocode
without a house number.
"""
import csv
import json

SOURCE_CSV = "kremenchuk_branch_addresses_grouped.csv"
LEGACY_JSON = "data/kremenchuk_addresses_legacy.json"
OUTPUT_JSON = "data/kremenchuk_addresses.json"
CITY_FILTER = "м. Кременчук"

seen = set()
records = []


def add(street, house, cherga, pid_cherga):
    key = ("Кременчук", street, house, cherga, pid_cherga)
    if key in seen:
        return
    seen.add(key)
    records.append({
        "city": "Кременчук",
        "street": street,
        "house_number": house,
        "cherga": cherga,
        "pid_cherga": pid_cherga,
    })


with open(SOURCE_CSV, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f, delimiter=";"):
        if row["населений_пункт"].strip() != CITY_FILTER:
            continue
        street = row["вулиця"].strip()
        cherga = int(row["черга"])
        pid_cherga = int(row["підчерга"])
        for house in row["будинки"].split(","):
            house = house.strip()
            if house:
                add(street, house, cherga, pid_cherga)

with open(LEGACY_JSON, encoding="utf-8") as f:
    for rec in json.load(f):
        add(rec["street"].strip(), rec["house_number"].strip(), rec["cherga"], rec["pid_cherga"])

with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)

print(f"total_records={len(records)}")

with open(OUTPUT_JSON, encoding="utf-8") as f:
    check = json.load(f)
print(f"json_load_ok={len(check) == len(records)}")
