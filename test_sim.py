#!/usr/bin/env python3
"""Sim tests for overtime-calculator (no server, no LLM)."""
import sys

import overtime_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    # (a) Rs 26,000/month, 20 OT hrs, 2x: hourly 26000/26/8=125,
    #     OT rate 250, OT pay 5000, total 31000
    r = overtime_engine.build(overtime_engine.parse_inputs(
        {"monthly_wages": 26000, "ot_hours": 20}))
    check("a: hourly 125", r["hourly_rate"] == 125, str(r["hourly_rate"]))
    check("a: OT rate 250", r["ot_rate_per_hour"] == 250)
    check("a: OT pay 5000", r["ot_pay"] == 5000, str(r["ot_pay"]))
    check("a: total 31000", r["total_pay"] == 31000)
    check("a: no warnings", r["warnings"] == [], str(r["warnings"]))
    # (b) 1.5x multiplier (state/contract variation): OT rate 187.50, pay 3750
    r = overtime_engine.build(overtime_engine.parse_inputs(
        {"monthly_wages": 26000, "ot_hours": 20, "multiplier": 1.5}))
    check("b: 1.5x OT pay 3750", r["ot_pay"] == 3750, str(r["ot_pay"]))
    check("b: multiplier warning", len(r["warnings"]) == 1, str(r["warnings"]))
    # (c) zero OT hours -> zero OT pay, total = monthly
    r = overtime_engine.build(overtime_engine.parse_inputs(
        {"monthly_wages": 26000, "ot_hours": 0}))
    check("c: zero OT", r["ot_pay"] == 0 and r["total_pay"] == 26000)
    # (d) quarterly cap warning at 60 hrs
    r = overtime_engine.build(overtime_engine.parse_inputs(
        {"monthly_wages": 26000, "ot_hours": 10, "quarterly_ot_hours": 60}))
    check("d: cap warning", any("50-hour" in w for w in r["warnings"]), str(r["warnings"]))
    # (e) exactly 50 quarterly hours -> no cap warning
    r = overtime_engine.build(overtime_engine.parse_inputs(
        {"monthly_wages": 26000, "ot_hours": 10, "quarterly_ot_hours": 50}))
    check("e: 50 hrs no warning", r["warnings"] == [], str(r["warnings"]))
    # (f) custom divisors: 30000 / 30 / 10 = 100/hr, 2x = 200, 5 hrs = 1000
    r = overtime_engine.build(overtime_engine.parse_inputs(
        {"monthly_wages": 30000, "ot_hours": 5, "working_days_per_month": 30,
         "hours_per_day": 10}))
    check("f: custom divisors 1000", r["hourly_rate"] == 100 and r["ot_pay"] == 1000, str(r))
    # validation
    for bad, why in [
            ({"monthly_wages": 0, "ot_hours": 5}, "zero wages"),
            ({"monthly_wages": -1, "ot_hours": 5}, "negative wages"),
            ({"monthly_wages": 26000, "ot_hours": -1}, "negative OT"),
            ({"monthly_wages": 26000, "ot_hours": 5, "multiplier": 0.5}, "multiplier < 1"),
            ({"monthly_wages": 26000, "ot_hours": 5, "multiplier": 6}, "multiplier > 5"),
            ({"monthly_wages": 26000, "ot_hours": 5, "working_days_per_month": 32}, "days > 31"),
            ({"monthly_wages": 26000, "ot_hours": 5, "quarterly_ot_hours": 40, "days_elapsed": 1}, "extra key ignored?"),
            ("not a dict", "non-dict"),
    ]:
        try:
            # the "extra key ignored" case must NOT raise — it is a valid
            # payload with an unknown extra key, which parse ignores
            overtime_engine.parse_inputs(bad)
            check("reject: " + why, why.startswith("extra key"), "no ValueError")
        except ValueError:
            check("reject: " + why, not why.startswith("extra key"))
    # export renders
    r = overtime_engine.build(overtime_engine.parse_inputs(
        {"monthly_wages": 26000, "ot_hours": 20}))
    md = overtime_engine.export_text(r, "md")
    check("export md has OT pay", "5,000.00" in md, md[:200])
    check("export md cites s.59", "s.59" in md)
    txt = overtime_engine.export_text(r, "txt")
    check("export txt has total", "31,000.00" in txt)

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
