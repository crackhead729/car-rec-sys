import json

unique_keys = set()

with open("../data/data.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            obj = json.loads(line)
            unique_keys.update(obj.keys())

for key in sorted(unique_keys):
    print(key)

