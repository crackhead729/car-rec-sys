import json

with open("../data/visorlistings.json", 'r') as vin:
    data = json.load(vin)

fmt = [f"{item['vin']}, {item['year']};\n" for item in data]

with open("../data/vin_year_input.txt", 'w', encoding="utf-8") as out:
    out.writelines(fmt)
