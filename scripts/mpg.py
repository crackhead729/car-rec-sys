import json
import re
from collections import Counter

RAW_DATA_PATH = "../data/data.jsonl"
CLEAN_INPUTS_PATH = "../data/cleaned_inputs.jsonl"
FINAL_OUTPUT_PATH = "../data/data_with_mpg.jsonl"

INPUT_FIELDS = [
    "vin",
    "ModelYear",
    "BodyClass",
    "DriveType",
    "FuelTypePrimary",
    "FuelTypeSecondary",
    "ElectrificationLevel",
    "CurbWeightLB",
    "GVWR",
    "EngineHP",
    "DisplacementL",
    "EngineCylinders",
    "Turbo",
    "OtherEngineInfo",
]

CATEGORICAL_TO_INSPECT = [
    "BodyClass",
    "DriveType",
    "FuelTypePrimary",
    "ElectrificationLevel",
    "Turbo",
]


# ---------------------------------------------------------
# STEP 1: Extract only the input fields into cleaned_inputs.jsonl
# ---------------------------------------------------------
def step1_extract_inputs():
    count = 0
    with open(RAW_DATA_PATH, "r", encoding="utf-8") as f_in, open(
        CLEAN_INPUTS_PATH, "w", encoding="utf-8"
    ) as f_out:
        for line in f_in:
            if not line.strip():
                continue
            row = json.loads(line)
            subset = {k: row.get(k) for k in INPUT_FIELDS}
            f_out.write(json.dumps(subset) + "\n")
            count += 1
    print(f"[Step 1] Extracted {count:,} records into {CLEAN_INPUTS_PATH}\n")


# ---------------------------------------------------------
# STEP 2: Inspect unique values attained by those fields
# ---------------------------------------------------------
def step2_inspect_values():
    value_counts = {col: Counter() for col in CATEGORICAL_TO_INSPECT}
    weight_covered = 0
    total = 0

    with open(CLEAN_INPUTS_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            total += 1
            for col in CATEGORICAL_TO_INSPECT:
                val = row.get(col)
                value_counts[col][val if val not in (None, "") else "<MISSING>"] += 1

            if row.get("CurbWeightLB") or row.get("GVWR"):
                weight_covered += 1

    print(f"[Step 2] Weight Coverage (CurbWeightLB or GVWR): {weight_covered:,}/{total:,} ({weight_covered/total*100:.1f}%)\n")
    for col, counter in value_counts.items():
        print(f"--- Distinct values for {col} (top 15) ---")
        for val, cnt in counter.most_common(15):
            print(f"  {str(val):<55} {cnt:>7,}")
        print()


# ---------------------------------------------------------
# STEP 3: Calculate MPG and concatenate onto original data
# ---------------------------------------------------------

def parse_weight(row):
    cw = row.get("CurbWeightLB")
    if cw not in (None, ""):
        try:
            return float(cw)
        except ValueError:
            pass

    gvwr = str(row.get("GVWR") or "")
    matches = re.findall(r"([\d,]+)\s*lb", gvwr)
    if matches:
        max_gvwr = float(matches[-1].replace(",", ""))
        return max_gvwr * 0.78

    return 4000.0


def estimate_mpg_heuristic(row):
    fuel = str(row.get("FuelTypePrimary") or "").strip().lower()
    ev_level = str(row.get("ElectrificationLevel") or "").strip().lower()

    # 1. Catch all 4,114 Pure EVs (via FuelTypePrimary OR ElectrificationLevel)
    if fuel == "electric" or ev_level.startswith("bev"):
        return {"est_combined_mpg": None, "est_mpg_range": "EV (MPGe)"}

    weight = parse_weight(row)
    mpg = 105000.0 / max(weight, 2200.0)

    # 2. Aerodynamics tuned to your exact BodyClass values
    body = str(row.get("BodyClass") or "").lower()
    if any(k in body for k in ["sedan", "hatchback", "coupe", "wagon", "convertible"]):
        mpg *= 1.05
    elif any(k in body for k in ["crossover", "cuv", "sport utility", "suv"]):
        mpg *= 0.95
    elif any(k in body for k in ["minivan", "van", "pickup"]):
        mpg *= 0.88
    elif "incomplete" in body:
        mpg *= 0.82

    # 3. Drivetrain tuned to your exact DriveType values
    drive = str(row.get("DriveType") or "").lower()
    if "fwd" in drive or "front" in drive:
        mpg *= 1.03
    elif "4x2" in drive or "rwd" in drive or "2wd" in drive:
        mpg *= 1.00
    elif any(k in drive for k in ["4wd", "awd", "4x4", "all-wheel", "4-wheel"]):
        mpg *= 0.94

    # 4. Horsepower penalty
    hp = row.get("EngineHP")
    if hp not in (None, ""):
        try:
            hp_val = float(hp)
            if hp_val > 200:
                mpg -= (hp_val - 200) / 55.0
        except ValueError:
            pass

    # 5. Exact ElectrificationLevel & FuelTypePrimary multipliers
    if ev_level.startswith("mild hev"):
        mpg *= 1.12
    elif ev_level.startswith("phev"):
        mpg *= 1.35  # Blended / hybrid operating mode
    elif ev_level.startswith("strong hev") or ev_level.startswith("hev"):
        mpg *= 1.45
    elif "diesel" in fuel:
        mpg *= 1.20
    elif "ethanol" in fuel or "e85" in fuel:
        mpg *= 0.75  # E85 has lower energy density than gasoline

    # 6. Model year efficiency drift
    year = row.get("ModelYear")
    if year not in (None, ""):
        try:
            mpg += (int(year) - 2020) * 0.3
        except ValueError:
            pass

    est = round(max(mpg, 10.0), 1)
    return {
        "est_combined_mpg": est,
        "est_mpg_range": f"{int(round(est - 2))}-{int(round(est + 2))}",
    }


def step3_concatenate_mpg():
    estimated_count = 0
    ev_count = 0
    mpg_values = []

    with open(RAW_DATA_PATH, "r", encoding="utf-8") as f_raw, open(
        CLEAN_INPUTS_PATH, "r", encoding="utf-8"
    ) as f_clean, open(FINAL_OUTPUT_PATH, "w", encoding="utf-8") as f_out:
        for raw_line, clean_line in zip(f_raw, f_clean):
            if not raw_line.strip():
                continue
            full_rec = json.loads(raw_line)
            clean_rec = json.loads(clean_line)

            mpg_fields = estimate_mpg_heuristic(clean_rec)
            full_rec.update(mpg_fields)

            if mpg_fields["est_combined_mpg"] is not None:
                estimated_count += 1
                mpg_values.append(mpg_fields["est_combined_mpg"])
            else:
                ev_count += 1

            f_out.write(json.dumps(full_rec) + "\n")

    total = estimated_count + ev_count
    avg_mpg = sum(mpg_values) / len(mpg_values) if mpg_values else 0
    print(f"[Step 3] Completed! Saved to {FINAL_OUTPUT_PATH}")
    print(f"  - Vehicles with numeric MPG: {estimated_count:,} ({estimated_count/total*100:.1f}%)")
    print(f"  - Pure EVs flagged:          {ev_count:,} ({ev_count/total*100:.1f}%)")
    print(f"  - Fleet MPG range:           {min(mpg_values):.1f} – {max(mpg_values):.1f} MPG (Mean: {avg_mpg:.1f} MPG)")

if __name__ == "__main__":
    # step1_extract_inputs()
    # step2_inspect_values()
    step3_concatenate_mpg()
