#!/usr/bin/env node
/**
 * UPS, FedEx, and USPS DIM-139 / DIM-166 Dimensional Weight & 32/44/48 ECT Box-Strength Calculator.
 * Zero-dependency Node.js module and CLI.
 */

const CARRIER_DIVISORS = {
  ups: 139,
  fedex: 139,
  usps: 166,
};

const ECT_SPECS = [
  { grade: "32 ECT", wall: "Single-Wall", maxWeightLb: 65, maxUnitedIn: 75 },
  { grade: "44 ECT", wall: "Single-Wall Heavy-Duty", maxWeightLb: 95, maxUnitedIn: 95 },
  { grade: "48 ECT", wall: "Double-Wall", maxWeightLb: 120, maxUnitedIn: 105 },
];

function calcDimWeight(lengthIn, widthIn, heightIn, divisor = 139) {
  if (lengthIn <= 0 || widthIn <= 0 || heightIn <= 0) {
    throw new Error("Box dimensions must be positive numbers.");
  }
  const cubicIn = lengthIn * widthIn * heightIn;
  if (divisor === 166 && cubicIn <= 1728) {
    return 0;
  }
  return Math.ceil(cubicIn / divisor);
}

function recommendEct(actualWeightLb, lengthIn, widthIn, heightIn, fragile = false) {
  const unitedIn = lengthIn + widthIn + heightIn;
  for (const spec of ECT_SPECS) {
    if (actualWeightLb <= spec.maxWeightLb && unitedIn <= spec.maxUnitedIn) {
      if (fragile && spec.grade === "32 ECT" && actualWeightLb > 30) {
        continue;
      }
      return {
        recommended_ect: spec.grade,
        wall_type: spec.wall,
        united_inches: Number(unitedIn.toFixed(2)),
        max_gross_weight_lb: spec.maxWeightLb,
      };
    }
  }
  return {
    recommended_ect: "48 ECT (or 51+ ECT Double-Wall)",
    wall_type: "Double-Wall Heavy Freight",
    united_inches: Number(unitedIn.toFixed(2)),
    max_gross_weight_lb: 120,
  };
}

function analyzeShipment({ lengthIn, widthIn, heightIn, actualWeightLb, carrier = "ups", fragile = false }) {
  const key = String(carrier).toLowerCase();
  if (!CARRIER_DIVISORS[key]) {
    throw new Error(`Unsupported carrier '${carrier}'. Use ups, fedex, or usps.`);
  }
  const divisor = CARRIER_DIVISORS[key];
  const cubicIn = Number((lengthIn * widthIn * heightIn).toFixed(2));
  const dimWeightLb = calcDimWeight(lengthIn, widthIn, heightIn, divisor);
  const actualCeil = Math.ceil(actualWeightLb);
  const billableWeightLb = Math.max(actualCeil, dimWeightLb);
  const lengthPlusGirthIn = Number((lengthIn + 2 * (widthIn + heightIn)).toFixed(2));
  return {
    carrier: key.toUpperCase(),
    dim_divisor: divisor,
    dimensions_in: { length: lengthIn, width: widthIn, height: heightIn },
    cubic_inches: cubicIn,
    length_plus_girth_in: lengthPlusGirthIn,
    actual_weight_lb: actualWeightLb,
    dim_weight_lb: dimWeightLb,
    billable_weight_lb: billableWeightLb,
    billed_by: dimWeightLb > actualCeil ? "DIM" : "ACTUAL",
    ect_recommendation: recommendEct(actualWeightLb, lengthIn, widthIn, heightIn, fragile),
  };
}

module.exports = { calcDimWeight, recommendEct, analyzeShipment, CARRIER_DIVISORS };

if (require.main === module) {
  const args = process.argv.slice(2);
  if (args.length < 4) {
    console.error("Usage: node dim_weight_calculator.js <length> <width> <height> <weight_lb> [ups|fedex|usps]");
    process.exit(1);
  }
  const [l, w, h, wt, carrier = "ups"] = args;
  const out = analyzeShipment({
    lengthIn: Number(l),
    widthIn: Number(w),
    heightIn: Number(h),
    actualWeightLb: Number(wt),
    carrier,
  });
  console.log(JSON.stringify(out, null, 2));
}
