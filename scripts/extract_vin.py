import json

with open("../data/vin.txt", 'w') as out:
    with open("../data/visorlistings.json", 'r') as vin:
        data = json.load(vin)
        for item in data:
            print(item['vin'], file=out)

