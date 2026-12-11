#!/usr/bin/env python3
"""UPS, FedEx, and USPS DIM-139 / DIM-166 Dimensional Weight & 32/44/48 ECT Box-Strength Calculator."""
import argparse
import csv
import json
import math
from pathlib import Path
from typing import Dict, List, Optional

CARRIER_DIVISORS: Dict[str, int] = {
    "ups": 139,
    "fedex": 139,
    "usps": 166,
}

# Standard corrugated Edge Crush Test (ECT) specifications per Rule 41 / Item 222
ECT_SPECS = [
    {"grade": "32 ECT", "wall": "Single-Wall", "max_weight_lb": 65, "max_united_in": 75},
    {"grade": "44 ECT", "wall": "Single-Wall Heavy-Duty", "max_weight_lb": 95, "max_united_in": 95},
    {"grade": "48 ECT", "wall": "Double-Wall", "max_weight_lb": 120, "max_united_in": 105},
]


def calc_dim_weight(length_in: float, width_in: float, height_in: float, divisor: int = 139) -> int:
    """Return carrier-rounded dimensional weight in whole pounds (ceiling)."""
    if length_in <= 0 or width_in <= 0 or height_in <= 0:
        raise ValueError("Box dimensions must be positive numbers.")
    cubic_in = length_in * width_in * height_in
    # USPS applies DIM weight only when cubic volume exceeds 1,728 cu in (1 cubic foot)
    if divisor == 166 and cubic_in <= 1728:
        return 0
    return math.ceil(cubic_in / divisor)


def recommend_ect(actual_weight_lb: float, length_in: float, width_in: float, height_in: float, fragile: bool = False) -> Dict[str, object]:
    """Recommend corrugated ECT strength grade (32, 44, or 48 ECT) from weight and united inches."""
    united_in = length_in + width_in + height_in
    for spec in ECT_SPECS:
        if actual_weight_lb <= spec["max_weight_lb"] and united_in <= spec["max_united_in"]:
            if fragile and spec["grade"] == "32 ECT" and actual_weight_lb > 30:
                continue
            return {
                "recommended_ect": spec["grade"],
                "wall_type": spec["wall"],
                "united_inches": round(united_in, 2),
                "max_gross_weight_lb": spec["max_weight_lb"],
            }
    return {
        "recommended_ect": "48 ECT (or 51+ ECT Double-Wall)",
        "wall_type": "Double-Wall Heavy Freight",
        "united_inches": round(united_in, 2),
        "max_gross_weight_lb": 120,
    }


def analyze_shipment(length_in: float, width_in: float, height_in: float, actual_weight_lb: float, carrier: str = "ups", fragile: bool = False) -> Dict[str, object]:
    """Compute cubic volume, dimensional weight, billable weight, and ECT box strength."""
    carrier_key = carrier.lower()
    if carrier_key not in CARRIER_DIVISORS:
        raise ValueError(f"Unsupported carrier '{carrier}'. Choose from: {', '.join(CARRIER_DIVISORS)}")
    divisor = CARRIER_DIVISORS[carrier_key]
    cubic_in = round(length_in * width_in * height_in, 2)
    dim_lb = calc_dim_weight(length_in, width_in, height_in, divisor)
    actual_ceil = math.ceil(actual_weight_lb)
    billable_lb = max(actual_ceil, dim_lb)
    girth_plus_length = round(length_in + 2 * (width_in + height_in), 2)
    ect = recommend_ect(actual_weight_lb, length_in, width_in, height_in, fragile=fragile)
    return {
        "carrier": carrier_key.upper(),
        "dim_divisor": divisor,
        "dimensions_in": {"length": length_in, "width": width_in, "height": height_in},
        "cubic_inches": cubic_in,
        "length_plus_girth_in": girth_plus_length,
        "actual_weight_lb": actual_weight_lb,
        "dim_weight_lb": dim_lb,
        "billable_weight_lb": billable_lb,
        "billed_by": "DIM" if dim_lb > actual_ceil else "ACTUAL",
        "ect_recommendation": ect,
    }


def find_best_rsc_box(item_l: float, item_w: float, item_h: float, actual_weight_lb: float, padding_in: float = 1.0, csv_path: Optional[Path] = None) -> List[Dict[str, object]]:
    """Find the smallest standard RSC boxes from data/standard_rsc_boxes.csv that fit the item + padding."""
    path = csv_path or (Path(__file__).resolve().parent / "data" / "standard_rsc_boxes.csv")
    need = sorted([item_l + 2 * padding_in, item_w + 2 * padding_in, item_h + 2 * padding_in], reverse=True)
    matches = []
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dims = sorted([float(row["length_in"]), float(row["width_in"]), float(row["height_in"])], reverse=True)
            if dims[0] >= need[0] and dims[1] >= need[1] and dims[2] >= need[2] and float(row["max_gross_weight_lb"]) >= actual_weight_lb:
                matches.append({
                    "sku_size": row["sku_size"],
                    "cubic_in": int(row["cubic_in"]),
                    "dim_weight_139_lb": int(row["dim_weight_139_lb"]),
                    "recommended_ect": row["recommended_ect"],
                    "typical_use": row["typical_use"],
                })
    matches.sort(key=lambda x: x["cubic_in"])
    return matches[:5]


def main() -> None:
    parser = argparse.ArgumentParser(description="Corrugated Box DIM-139 Weight & 32/44/48 ECT Calculator")
    parser.add_argument("--length", "-l", type=float, required=True, help="Length in inches")
    parser.add_argument("--width", "-w", type=float, required=True, help="Width in inches")
    parser.add_argument("--height", "-H", type=float, required=True, help="Height in inches")
    parser.add_argument("--weight", "-m", type=float, required=True, help="Actual gross weight in pounds")
    parser.add_argument("--carrier", "-c", choices=["ups", "fedex", "usps"], default="ups", help="Carrier DIM rule (default: ups)")
    parser.add_argument("--fragile", action="store_true", help="Upgrade ECT grade for fragile items >30 lb")
    parser.add_argument("--suggest-boxes", action="store_true", help="Suggest matching standard RSC boxes")
    parser.add_argument("--padding", type=float, default=1.0, help="Cushioning padding per side in inches (default: 1.0)")
    args = parser.parse_args()

    result = analyze_shipment(args.length, args.width, args.height, args.weight, carrier=args.carrier, fragile=args.fragile)
    if args.suggest_boxes:
        result["suggested_rsc_boxes"] = find_best_rsc_box(args.length, args.width, args.height, args.weight, padding_in=args.padding)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
