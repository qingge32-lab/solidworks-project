"""Check angular displacement of a fixed-axis gear pair from CSV samples."""
import argparse
import csv
import json
import math


def check(stream, ratio, tolerance):
    """Compare unwrapped rotations from the initial pose. Both axes use CCW+."""
    rows = csv.DictReader(stream, strict=True)
    keys = ("driver_deg", "driven_deg")
    fields = rows.fieldnames or []
    if not set(keys).issubset(fields) or len(set(fields)) != len(fields):
        raise ValueError("Require unique headers including driver_deg,driven_deg")
    previous = first = None
    driver = driven = travel = 0.0
    worst = -1.0
    count = 0
    for row in rows:
        line = rows.line_num
        if None in row or None in row.values():
            raise ValueError(f"Row {line}: inconsistent column count")
        try:
            now = tuple(float(row[k]) for k in keys)
        except ValueError:
            raise ValueError(f"Row {line}: expected numeric angles") from None
        if not all(map(math.isfinite, now)):
            raise ValueError(f"Row {line}: nonfinite angle")
        count += 1
        if previous is not None:
            dx, dy = (math.remainder(b - a, 360) for a, b in zip(previous, now))
            if max(abs(dx), abs(dx * ratio), abs(dy)) >= 180:
                raise ValueError(f"Row {line}: ambiguous step, sample more frequently")
            driver += dx
            driven += dy
            expected = driver * ratio
            travel = max(travel, abs(expected))
            error = abs(driven - expected)
            if first is None and error > tolerance:
                first = line
            if error > worst:
                worst, peak, target, actual = error, line, expected, driven
        previous = now
    if count < 2 or travel <= tolerance:
        raise ValueError("Insufficient motion or samples for this tolerance")
    return dict(status="pass" if first is None else "fail", samples=count,
                ratio=ratio, tolerance_deg=tolerance, first_failure_row=first,
                max_error_deg=worst, row=peak, expected_deg=target, actual_deg=actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("driver_teeth", type=int, help="parent count for a sector gear")
    parser.add_argument("driven_teeth", type=int)
    parser.add_argument("--mesh", choices=("external", "internal"), required=True)
    parser.add_argument("--tol-deg", type=float, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if min(args.driver_teeth, args.driven_teeth) <= 0:
            raise ValueError("Teeth must be positive")
        if not math.isfinite(args.tol_deg) or args.tol_deg < 0:
            raise ValueError("Tolerance must be finite and nonnegative")
        ratio = args.driver_teeth / args.driven_teeth
        if ratio == 0:
            raise ValueError("Ratio too small")
        with open(args.csv, encoding="utf-8-sig", newline="") as stream:
            result = check(stream, -ratio if args.mesh == "external" else ratio, args.tol_deg)
    except (ValueError, OSError, OverflowError, csv.Error) as exc:
        if not args.json:
            parser.error(str(exc))
        print(json.dumps(dict(status="invalid", error=str(exc))))
        return 2
    if args.json:
        print(json.dumps(result, allow_nan=False))
    else:
        print(" ".join(f"{k}={v}" for k, v in result.items()))
    return int(result["status"] == "fail")


if __name__ == "__main__":
    raise SystemExit(main())
