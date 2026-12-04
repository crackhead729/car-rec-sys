import heapq as hpq
import json
import math
import numpy as np

DATAPATH = "./data/cleaned.jsonl"
KENMORE = (47.7528, -122.2472)
R = 6371e3
METERS_PER_MILE = 1609.344

display_fields = [
    "year",
    "make",
    "model",
    "price",
    "miles",
    "est_combined_mpg",
    "safety_score",
    "inventoryType",
    "BodyClass",
    "DriveType",
    "ElectrificationLevel",
    "Seats",
    "dealerName",
    "VIN"
]

LOG_FIELDS = {"distance", "price", "miles"}
HIGHER_IS_BETTER = {"est_combined_mpg", "safety_score"}

SOFT = {
    "distance": (1.5, []),
    "price": (3.5, []),
    "miles": (1.0, []),
    "est_combined_mpg": (2.0, []),
    "safety_score": (1.5, [])
}

def haversine(p1, p2):
    (lat1, lon1), (lat2, lon2) = p1, p2
    rlat1 = lat1 * math.pi / 180
    rlat2 = lat2 * math.pi / 180
    del_rlat = (lat2 - lat1) * math.pi / 180
    del_lon = (lon2 - lon1) * math.pi / 180

    a = (math.sin(del_rlat / 2) ** 2 +
         math.cos(rlat1) * math.cos(rlat2) * (math.sin(del_lon / 2) ** 2))
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def haversine_dist(row):
    return haversine(KENMORE, (row["latitude"], row["longitude"]))

def transform_val(field, val):
    if field in LOG_FIELDS:
        return math.log1p(max(0.0, float(val)))
    return float(val)

def get_softconstr_meanstd():
    ret = {}
    with open(DATAPATH) as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            row["distance"] = haversine_dist(row)
            for field, tup in SOFT.items():
                if row.get(field) is not None:
                    tup[1].append(transform_val(field, row[field]))
    for field, tup in SOFT.items():
        std = np.std(tup[1])
        ret[field] = (np.mean(tup[1]), std if std > 0 else 1.0)
    return ret

MEANSTD = get_softconstr_meanstd()

def cosine_similarity(v1, v2):
    denom = np.linalg.norm(v1) * np.linalg.norm(v2)
    if denom == 0:
        return 0.0
    return float(v1 @ v2 / denom)

def build_feature_vector(car, weights):
    vec = []
    for field in SOFT:
        mean, std = MEANSTD[field]
        val = transform_val(field, car[field])
        z = (val - mean) / std if field in HIGHER_IS_BETTER else (mean - val) / std
        vec.append(z * weights[field])
    return np.array(vec)

def passes_hard_filters(car, hard_filters):
    if hard_filters.get("inventoryType") and car.get("inventoryType") != hard_filters["inventoryType"]:
        return False
    seats = car.get("Seats")
    if hard_filters.get("min_seats") and (int(seats) if seats else 0) < hard_filters["min_seats"]:
        return False
    if hard_filters.get("max_dist") and car["distance"] > hard_filters["max_dist"]:
        return False
    return True

def get_score(car, weights, pref_vector):
    car["distance"] = haversine_dist(car)
    car_vec = build_feature_vector(car, weights)
    return cosine_similarity(car_vec, pref_vector)

def get_car_by_id(target_id):
    with open(DATAPATH) as f:
        for index, line in enumerate(f):
            if not line.strip():
                continue
            if index == target_id:
                row = json.loads(line)
                row["distance"] = haversine_dist(row)
                return row
    return None

def rank(pref_vector, size, weights, hard_filters, exclude_id=None):
    best_by_model = {}
    with open(DATAPATH) as f:
        for index, line in enumerate(f):
            if not line.strip() or index == exclude_id:
                continue
            row = json.loads(line)
            row["distance"] = haversine_dist(row)

            if not passes_hard_filters(row, hard_filters):
                continue

            s = get_score(row, weights, pref_vector)
            key = (row.get("year"), row.get("make"), row.get("model"))
            if key not in best_by_model or s > best_by_model[key][0]:
                best_by_model[key] = (s, index, row)

    return hpq.nlargest(size, best_by_model.values(), key=lambda x: x[0])

def format_val(field, val):
    if val is None or val == "":
        return "-"
    if field == "price":
        return f"${int(float(val)):,}"
    if field == "miles":
        return f"{int(float(val)):,}"
    if field == "est_combined_mpg":
        return f"{float(val):.1f}"
    if field == "dealerName":
        s = str(val)
        return s[:22] + ".." if len(s) > 24 else s
    return str(val)

def print_table(results):
    if not results:
        print("\nNo matching cars found.\n")
        return

    headers = ["ID", "Score", "Dist(mi)"] + display_fields
    rows = []
    for s, idx, car in results:
        dist_mi = f"{car['distance'] / METERS_PER_MILE:.1f}"
        row = [str(idx), f"{s:.3f}", dist_mi] + [format_val(f, car.get(f)) for f in display_fields]
        rows.append(row)

    widths = [max(len(h), *(len(r[i]) for r in rows)) for i, h in enumerate(headers)]
    fmt = " | ".join(f"{{:<{w}}}" for w in widths)

    print("\n" + fmt.format(*headers))
    print("-" * (sum(widths) + 3 * (len(widths) - 1)))
    for r in rows:
        print(fmt.format(*r))
    print()

def prompt_hard_filters():
    inv_type = input("Filter inventoryType (new/used/certified/blank for any): ").strip() or None
    min_seats_raw = input("Minimum seats (blank for any): ").strip()
    min_seats = int(min_seats_raw) if min_seats_raw else None
    max_dist_raw = input("Max distance in miles (blank for any): ").strip()
    max_dist = float(max_dist_raw) * METERS_PER_MILE if max_dist_raw else None
    return {
        "inventoryType": inv_type,
        "min_seats": min_seats,
        "max_dist": max_dist
    }

def main():
    default_weights = {f: w for f, (w, _) in SOFT.items()}

    while True:
        mode = input("Select mode - [1] Ranking or [2] Similar cars (or 'q' to quit): ").strip().lower()
        if mode == "q":
            break

        size = int(input("Enter number of results (pos int): "))

        if mode == "1":
            weights = {}
            for field, default_w in default_weights.items():
                raw = input(f"Enter {field} weight (default {default_w}): ").strip()
                weights[field] = float(raw) if raw else default_w

            hard_filters = prompt_hard_filters()
            pref = np.array([weights[f] for f in SOFT])
            results = rank(pref, size, weights, hard_filters)
            print_table(results)

        elif mode == "2":
            target_id = int(input("Enter target car ID: "))
            target_car = get_car_by_id(target_id)
            if not target_car:
                print(f"\nCar ID {target_id} not found.\n")
                continue

            print("\nTarget Car:")
            print_table([(1.0, target_id, target_car)])

            hard_filters = prompt_hard_filters()
            target_vec = build_feature_vector(target_car, default_weights)
            results = rank(target_vec, size, default_weights, hard_filters, exclude_id=target_id)
            print("Similar Cars:")
            print_table(results)

if __name__ == "__main__":
    main()
