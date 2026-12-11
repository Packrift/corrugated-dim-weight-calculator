# Corrugated DIM-139 Weight & 32/44/48 ECT Box-Strength Calculator

Open-source Python and Node.js CLI utilities plus a 30-size standard Regular Slotted Container (RSC) corrugated box dataset for calculating **UPS, FedEx, and USPS dimensional (DIM) weight**, billable weight, and **32 / 44 / 48 ECT corrugated box strength** grades.

Prefer an interactive browser tool? Use the web calculators at Packrift:
- [DIM Weight Calculator](https://packrift.com/pages/dim-weight-calculator)
- [Corrugated Box Size Finder](https://packrift.com/pages/box-size-finder)

## Carrier DIM Weight Formulas

| Carrier | DIM Divisor | Rule Summary |
| :--- | :--- | :--- |
| **UPS** | `139` | `ceil((L * W * H) / 139)` for standard retail and commercial parcels |
| **FedEx** | `139` | `ceil((L * W * H) / 139)` for standard domestic and ground shipments |
| **USPS** | `166` | `ceil((L * W * H) / 166)` when cubic volume exceeds `1,728 cu in` (1 cubic foot) |

Billable weight equals `max(ceil(actual_weight_lb), dim_weight_lb)`.

## Corrugated ECT Strength Guidelines (Rule 41 / Item 222)

| ECT Grade | Wall Construction | Max Gross Weight | Max United Inches (L+W+H) |
| :--- | :--- | :--- | :--- |
| **32 ECT** | Single-Wall | 65 lb | 75 in |
| **44 ECT** | Single-Wall Heavy-Duty | 95 lb | 95 in |
| **48 ECT** | Double-Wall | 120 lb | 105 in |

## Quick Start

### Python CLI

```bash
python3 dim_weight_calculator.py --length 16 --width 12 --height 8 --weight 5.5 --carrier ups --suggest-boxes
```

### Node.js CLI

```bash
node dim_weight_calculator.js 16 12 8 5.5 fedex
```

### Standard RSC Box Dataset

`data/standard_rsc_boxes.csv` includes 30 industry-standard RSC corrugated shipping carton dimensions (`6x6x6` through `24x24x24`) pre-calculated with cubic volume, DIM-139 weight, DIM-166 weight, recommended ECT grade, and maximum gross load.

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT License. Copyright (c) 2026 Packrift.
