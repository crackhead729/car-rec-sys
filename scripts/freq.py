import json
from collections import Counter

input_path = "../data/data.jsonl"

field_counts = Counter()
total_records = 0


def flatten_dict(d, parent_key="", sep="."):
    items = {}
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.update(flatten_dict(v, new_key, sep=sep))
        else:
            items[new_key] = v
    return items


with open(input_path, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue

        record = json.loads(line)
        total_records += 1

        flat = flatten_dict(record)
        for key, value in flat.items():
            if value is not None and value != "" and value != []:
                field_counts[key] += 1

print(f"records scanned: {total_records:,}\n")
print(f"{'fieldname':<45} {'count':>10} {'%':>8}")
print("-" * 65)

for field, count in field_counts.most_common():
    pct = (count / total_records * 100) if total_records else 0
    print(f"{field:<45} {count:>10,} {pct:>7.1f}%")
