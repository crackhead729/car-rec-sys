import json
import re
from collections import Counter

RAW_DATA_PATH = "../data/data.jsonl"
CLEAN_INPUTS_PATH = "../data/cleaned_inputs.jsonl"
FINAL_OUTPUT_PATH = "../data/data_with_mpg.jsonl"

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
    body = str(row.get("BodyClass") or "").lower()
    drive = str(row.get("DriveType") or "").lower()
    hp = row.get("EngineHP")
    weight = parse_weight(row)
    year = row.get("ModelYear")

    is_ev = fuel == "electric" or ev_level.startswith("bev")
    mpg = 485000.0 / max(weight, 3000.0) if is_ev else 105000.0 / max(weight, 2200.0)

    if any(k in body for k in ["sedan", "hatchback", "coupe", "wagon", "convertible"]):
        mpg *= 1.05
    elif any(k in body for k in ["crossover", "cuv", "sport utility", "suv"]):
        mpg *= 0.95
    elif any(k in body for k in ["minivan", "van", "pickup"]):
        mpg *= 0.88
    elif "incomplete" in body:
        mpg *= 0.82

    if "fwd" in drive or "front" in drive:
        mpg *= 1.03
    elif "4x2" in drive or "rwd" in drive or "2wd" in drive:
        mpg *= 1.00
    elif any(k in drive for k in ["4wd", "awd", "4x4", "all-wheel", "4-wheel"]):
        mpg *= 0.94

    if not is_ev and hp not in (None, ""):
        try:
            hp_val = float(hp)
            if hp_val > 200:
                mpg -= (hp_val - 200) / 55.0
        except ValueError:
            pass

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

    if year not in (None, ""):
        try:
            mpg += (int(year) - 2020) * (1.0 if is_ev else 0.3)
        except ValueError:
            pass

    if is_ev:
        mpg = max(55.0, min(145.0, mpg))
    est = round(max(mpg, 10.0), 1)
    return {
        "est_combined_mpg": est
    }


def concatenate_mpg():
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
    print(f"Saved to {FINAL_OUTPUT_PATH}")
    print(f"  - Vehicles with numeric MPG: {estimated_count:,} ({estimated_count/total*100:.1f}%)")
    print(f"  - Pure EVs flagged:          {ev_count:,} ({ev_count/total*100:.1f}%)")
    print(f"  - Fleet MPG range:           {min(mpg_values):.1f} – {max(mpg_values):.1f} MPG (Mean: {avg_mpg:.1f} MPG)")

if __name__ == "__main__":
    concatenate_mpg()
