# -*- coding: utf-8 -*-
"""
Rebuilds data/kremenchuk_addresses.json from the structured CSV export of the
Poltavaoblenergo outage schedule (kremenchuk_branch_addresses_grouped.csv),
replacing the earlier hand-transcribed version of this script.

Only "м. Кременчук" rows are kept — the branch's PDF also covers villages and
other towns (Горішні Плавні, Глобине, Кобеляки, ...) that are out of scope for
this city-only map. Rows with no house numbers at all (the PDF names the
street but gives no numbers) are skipped, same as the old script silently
dropped its own `add(..., [])` lines — there is nothing to geocode without a
house number.
"""
import csv
import json

SOURCE_CSV = "kremenchuk_branch_addresses_grouped.csv"
OUTPUT_JSON = "data/kremenchuk_addresses.json"
CITY_FILTER = "м. Кременчук"

records = []

with open(SOURCE_CSV, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f, delimiter=";"):
        if row["населений_пункт"].strip() != CITY_FILTER:
            continue
        street = row["вулиця"].strip()
        cherga = int(row["черга"])
        pid_cherga = int(row["підчерга"])
        for house in row["будинки"].split(","):
            house = house.strip()
            if not house:
                continue
            records.append({
                "city": "Кременчук",
                "street": street,
                "house_number": house,
                "cherga": cherga,
                "pid_cherga": pid_cherga,
            })

with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)

print(f"total_records={len(records)}")

with open(OUTPUT_JSON, encoding="utf-8") as f:
    check = json.load(f)
print(f"json_load_ok={len(check) == len(records)}")
