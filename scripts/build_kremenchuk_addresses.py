# -*- coding: utf-8 -*-
"""
Rebuilds data/kremenchuk_addresses.json by combining two sources:

1. The structured CSV export of the Poltavaoblenergo outage schedule
   (kremenchuk_branch_addresses_grouped.csv) — parsed from the December
   ("hruden-onovlenyj") PDF edition, which is newer than and differs in
   real content from the older public/HPV_26_27-sajt.pdf the legacy list
   below was transcribed from (confirmed e.g. "Квартальна, 14" under 2.1 —
   present in the old PDF, genuinely absent from the December one's raw
   text, not just dropped by the parser).
2. data/kremenchuk_addresses_legacy.json — the original hand-transcribed
   list this script used to generate directly, filtered down to RECOVERABLE
   below.

RECOVERABLE is not "everything the legacy list has that the CSV doesn't" —
that would silently resurrect addresses the December update actually removed
(like Квартальна above). It is only the (cherga, pid_cherga, street) triples
that were checked individually against the December PDF's own extracted text
and are still there verbatim — so their absence from the structured CSV is a
parsing miss (e.g. "Університетська 13 – 49/10", an en-dash with no comma,
breaks the CSV's comma-based row splitting), not a schedule change. Everything
else only in the legacy list is treated as superseded and left out.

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

# (cherga, pid_cherga, street) — legacy-only streets individually confirmed
# present in the December PDF's raw text; see the module docstring.
RECOVERABLE = {
    (1, 2, "Залізнична"), (1, 2, "О.Богаєвського"), (1, 2, "Приозерний"),
    (1, 2, "Трудовий"), (1, 2, "Ювілейний"),
    (2, 1, "Івана Мазепи"), (2, 1, "Гоголя"), (2, 1, "Манагарова"),
    (2, 1, "Площа Перемоги"), (2, 1, "б-р Українського Відродження"),
    (3, 2, "Євгена Патона"), (3, 2, "Білаша"), (3, 2, "Виноградна"),
    (3, 2, "Володимира Великого"), (3, 2, "Далекий"), (3, 2, "Крюківський"),
    (3, 2, "Максима Рильського"), (3, 2, "Паторжинського"), (3, 2, "Тупікова"),
    (3, 2, "Університетська"), (3, 2, "Ушинського"), (3, 2, "Франка"),
    (3, 2, "б-р Автокразівський"), (3, 2, "б-р Українського відродження"),
    (3, 2, "кварт. 297"),
    (5, 2, "2-й пр. Індустріальний"), (5, 2, "3-й пр. Індустріальний"),
    (5, 2, "4-й пр. Індустріальний"), (5, 2, "Автокразівський"),
    (5, 2, "Братів Майбородів"), (5, 2, "Віри Роїк"), (5, 2, "Дарвіна"),
    (5, 2, "Кропивницького"), (5, 2, "Польський"), (5, 2, "Саксаганського"),
    (5, 2, "Тесленка"), (5, 2, "Чєхова"), (5, 2, "Ягідний"),
    (5, 2, "б-р Українського Відродження"), (5, 2, "кварт. 287"),
}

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
        street = rec["street"].strip()
        cherga, pid_cherga = rec["cherga"], rec["pid_cherga"]
        if (cherga, pid_cherga, street) in RECOVERABLE:
            add(street, rec["house_number"].strip(), cherga, pid_cherga)

with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)

print(f"total_records={len(records)}")

with open(OUTPUT_JSON, encoding="utf-8") as f:
    check = json.load(f)
print(f"json_load_ok={len(check) == len(records)}")
