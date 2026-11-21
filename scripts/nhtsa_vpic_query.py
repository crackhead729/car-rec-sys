import requests, json
from itertools import islice

base = "https://vpic.nhtsa.dot.gov/api/"
api = "/vehicles/DecodeVINValuesBatch/"
url = base + api

input_path = "../data/vin_year_input.txt"
output_path = "../data/decoded_vins.jsonl"

with (
    open(input_path, "r") as f_in,
    open(output_path, "w") as f_out
):

    processed = 0
    while True:
        lines = [line.strip() for line in islice(f_in,50)]
        if not lines:
            break

        post_fields = {'format': 'json', 'data': " ".join(lines)};
        res = requests.post(url, data=post_fields);
        res.raise_for_status()

        data = res.json()
        result = data['Results']
        for vin in result:
            clean = {k : v for k,v in vin.items() if v}
            f_out.write(json.dumps(clean) + "\n")

        processed += 50
        print(f"processed: {processed}\n")
