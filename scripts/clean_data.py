import json
from collections import Counter

INPUT = "../data/data_with_mpg.jsonl"
OUTPUT = "../data/cleaned.jsonl"

safety_feature_fields = [
    "AdaptiveCruiseControl",
    "BlindSpotMon",
    "ForwardCollisionWarning",
    "LaneKeepSystem",
    "ParkAssist",
    "PedestrianAutomaticEmergencyBraking",
    "RearAutomaticEmergencyBraking",
]
vehicle_fields = [
    "BodyClass",
    "DriveType",
    "ElectrificationLevel",
    "Seats",
    "VIN",
    "VehicleType",
    "inventoryType",
    "dealerName",
    "make",
    "model",
    "miles",
    "latitude",
    "longitude",
    "price",
    "year",
    "est_combined_mpg"
]

def _normalize_body(val):
    s = str(val or "").lower()
    if any(k in s for k in ["sedan", "saloon"]):
        return "Sedan"
    if any(k in s for k in ["suv", "sport utility", "crossover", "cuv"]):
        return "SUV"
    if "pickup" in s:
        return "Pickup"
    if any(k in s for k in ["minivan", "van"]):
        return "Van"
    if any(k in s for k in ["hatchback", "liftback", "wagon"]):
        return "Hatchback/Wagon"
    if any(k in s for k in ["coupe", "convertible", "roadster"]):
        return "Coupe/Convertible"
    return ""


def _normalize_drive(val):
    s = str(val or "").lower()
    if any(k in s for k in ["awd", "4wd", "4x4", "all-wheel", "4-wheel"]):
        return "AWD/4WD"
    if "fwd" in s or "front" in s:
        return "FWD"
    if "rwd" in s or "rear" in s or "4x2" in s or "2wd" in s:
        return "RWD"
    return ""


def _normalize_ev(row):
    ev = str(row.get("ElectrificationLevel") or "").lower()
    fuel = str(row.get("FuelTypePrimary") or "").lower()
    if ev.startswith("bev") or fuel == "electric":
        return "BEV"
    if ev.startswith("phev"):
        return "PHEV"
    if "hev" in ev:
        return "HEV"
    if "diesel" in fuel:
        return "Diesel"
    if any(k in fuel for k in ["gasoline", "e85", "ffv"]):
        return "ICE"
    return ""


unidentified = {
    "BodyClass": Counter(),
    "DriveType": Counter(),
    "ElectrificationLevel": Counter(),
}
total_rows = 0

with (open(INPUT) as _in,
      open(OUTPUT, "w") as _out):
    for line in _in:
        if not line.strip():
            continue
        row = json.loads(line)

        safety_score = sum(1 for feature in safety_feature_fields
            if str(row.get(feature) or "").strip().lower() == "standard"
        )

        obj = {"safety_score" : safety_score}
        for feature in vehicle_fields:
            if feature == "ElectrificationLevel":
                norm = _normalize_ev(row)
                if norm == "":
                    raw_pair = f"EV={row.get('ElectrificationLevel')!r} | Fuel={row.get('FuelTypePrimary')!r}"
                    unidentified["ElectrificationLevel"][raw_pair] += 1
                obj["ElectrificationLevel"] = norm
                continue
            if feature not in row:
                continue

            val = row.get(feature)
            if feature == "BodyClass":
                norm = _normalize_body(val)
                if norm == "":
                    unidentified["BodyClass"][repr(val)] += 1
                val = norm
            elif feature == "DriveType":
                norm = _normalize_drive(val)
                if norm == "":
                    unidentified["DriveType"][repr(val)] += 1
                val = norm
            obj[feature] = val
        _out.write(json.dumps(obj) + "\n")

print(f"Processed {total_rows:,} rows -> {OUTPUT}\n")
for field, counts in unidentified.items():
    print(f"=== Unidentified {field} ({sum(counts.values()):,} total) ===")
    for raw_val, count in counts.most_common(15):
        print(f"  {count:>6,}x : {raw_val}")
    print()
