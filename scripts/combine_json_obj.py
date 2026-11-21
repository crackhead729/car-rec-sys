import json, ijson

input1 = "../data/visorlistings.json"
input2 = "../data/decoded_vins.jsonl"
output = "../data/data.jsonl"

with (
    open(input1, "r") as f_in1,
    open(input2, "r") as f_in2,
    open(output, "w") as f_out
):
    array_stream = ijson.items(f_in1, "item", use_float=True)
    jsonl_stream = (json.loads(line) for line in f_in2 if line.strip())

    for a, b in zip(array_stream, jsonl_stream):
        # nhtsa keys will overwrite visor.vin if collision
        merged_obj = {**a, **b}
        f_out.write(json.dumps(merged_obj, separators=(",", ":")) + "\n")
