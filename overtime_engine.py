#!/usr/bin/env python3
"""Overtime Calculator — item #107.

RULE VERIFIED 11 Nov 2026 (see README for sources):
- Factories Act 1948, s.59: a factory worker working >9 hours in a
  day or >48 hours in a week is entitled to overtime wages at TWICE
  the ordinary rate of wages. "Ordinary rate" = basic wages plus
  allowances (incl. cash equivalent of concessional-sale benefits),
  excluding bonus and overtime wages themselves (s.59(2); Supreme
  Court, 19 Jan 2026, Union of India v Heavy Vehicles Factory
  Employees' Union: all allowances count).
- Factories Act s.64 / state rules: overtime capped at 50 hours per
  quarter (flagged here, not enforced — the user may have an
  exemption). Delhi Shops & Establishments Act 1954 s.8, Karnataka
  Shops & Commercial Establishments Act 1961 s.8, Tamil Nadu Act
  1947 s.31 and Punjab Act 1958 s.7(2) also prescribe double rate.
  Some states / contract regimes differ — so the multiplier is a
  user-adjustable input defaulting to 2.0, never a hidden constant.
- Hourly rate uses the common 26-working-days-per-month / 8-hours-
  per-day divisor (monthly ordinary wages / 26 / 8). Both divisors
  are user-adjustable inputs, labelled as the standard convention.
Formula: hourly = monthly_ordinary_wages / working_days / hours_per_day
         ot_rate = hourly x multiplier
         ot_pay  = ot_rate x ot_hours
         total   = monthly_ordinary_wages + ot_pay
"""
MAX_OT_HOURS = 10000


def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    monthly = _num(payload.get("monthly_wages", payload.get("monthly_ordinary_wages")),
                   "monthly_ordinary_wages", minimum=0)
    if monthly == 0:
        raise ValueError("monthly_ordinary_wages must be > 0")
    ot_hours = _num(payload.get("ot_hours", payload.get("overtime_hours")),
                    "ot_hours", minimum=0, maximum=MAX_OT_HOURS)
    multiplier = _num(payload.get("multiplier", 2.0), "multiplier", minimum=1, maximum=5)
    days = _num(payload.get("working_days_per_month", 26), "working_days_per_month",
                minimum=1, maximum=31)
    hours = _num(payload.get("hours_per_day", 8), "hours_per_day", minimum=1, maximum=24)
    quarterly = payload.get("quarterly_ot_hours")
    q = None
    if quarterly is not None and str(quarterly).strip() != "":
        q = _num(quarterly, "quarterly_ot_hours", minimum=0)
    return {"monthly_wages": monthly, "ot_hours": ot_hours,
            "multiplier": multiplier, "working_days_per_month": days,
            "hours_per_day": hours, "quarterly_ot_hours": q}


def build(inp):
    hourly = inp["monthly_wages"] / inp["working_days_per_month"] / inp["hours_per_day"]
    ot_rate = hourly * inp["multiplier"]
    ot_pay = ot_rate * inp["ot_hours"]
    total = inp["monthly_wages"] + ot_pay
    warnings = []
    if inp["quarterly_ot_hours"] is not None and inp["quarterly_ot_hours"] > 50:
        warnings.append("Quarterly overtime of %s hours exceeds the 50-hour-per-quarter cap in Factories Act s.64 / state rules — check whether your establishment holds a state exemption." % _inr(inp["quarterly_ot_hours"]))
    if inp["multiplier"] != 2.0:
        warnings.append("Multiplier is %s, not the statutory 2.0 — confirm this is what your state Act / contract actually prescribes." % _inr(inp["multiplier"]))
    return {
        "title": "Overtime pay — %s OT hour(s) at %sx = Rs %s"
                 % (_inr(inp["ot_hours"]), _inr(inp["multiplier"]), _inr(round(ot_pay, 2))),
        "inputs": {"monthly_ordinary_wages": inp["monthly_wages"],
                   "ot_hours": inp["ot_hours"], "multiplier": inp["multiplier"],
                   "working_days_per_month": inp["working_days_per_month"],
                   "hours_per_day": inp["hours_per_day"],
                   "quarterly_ot_hours": inp["quarterly_ot_hours"]},
        "hourly_rate": round(hourly, 2),
        "ot_rate_per_hour": round(ot_rate, 2),
        "ot_pay": round(ot_pay, 2),
        "monthly_wages": round(inp["monthly_wages"], 2),
        "total_pay": round(total, 2),
        "formula": "Rs %s / %s days / %s hrs = Rs %s/hr; x %s = Rs %s/hr OT; x %s hrs = Rs %s"
                   % (_inr(inp["monthly_wages"]), _inr(inp["working_days_per_month"]),
                      _inr(inp["hours_per_day"]), _inr(round(hourly, 2)),
                      _inr(inp["multiplier"]), _inr(round(ot_rate, 2)),
                      _inr(inp["ot_hours"]), _inr(round(ot_pay, 2))),
        "warnings": warnings,
        "summary": [
            "Ordinary hourly rate: Rs %s." % _inr(round(hourly, 2)),
            "Overtime rate (%sx): Rs %s/hr." % (_inr(inp["multiplier"]), _inr(round(ot_rate, 2))),
            "Overtime pay for %s hour(s): Rs %s." % (_inr(inp["ot_hours"]), _inr(round(ot_pay, 2))),
            "Total pay (monthly wages + OT): Rs %s." % _inr(round(total, 2)),
        ],
        "footnotes": [
            "Rule: Factories Act 1948 s.59 — overtime at twice the ordinary rate of wages (work beyond 9 hrs/day or 48 hrs/week). Ordinary rate = basic + allowances, excluding bonus and OT wages.",
            "Delhi Shops & Establishments Act 1954 s.8, Karnataka Act 1961 s.8, Tamil Nadu Act 1947 s.31 and Punjab Act 1958 s.7(2) also prescribe double rate; some states/regimes differ — the multiplier above is adjustable for that reason.",
            "Quarterly overtime cap is 50 hours (Factories Act s.64 / state rules) unless the state grants an exemption.",
            "Hourly rate uses the standard 26-day / 8-hour divisor — change the inputs if your establishment uses different divisors.",
            "Estimate only — verify with your state's labour department / a labour-law adviser.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Formula:** %s" % result["formula"])
        lines.append("**Ordinary hourly rate:** Rs %s" % _inr(result["hourly_rate"]))
        lines.append("**Overtime rate/hr:** Rs %s" % _inr(result["ot_rate_per_hour"]))
        lines.append("**Overtime pay:** Rs %s" % _inr(result["ot_pay"]))
        lines.append("**Total pay:** Rs %s" % _inr(result["total_pay"]))
        if result["warnings"]:
            lines.append("")
            lines.append("## Warnings")
            for w in result["warnings"]:
                lines.append("- " + w)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Formula: %s" % result["formula"])
        lines.append("Ordinary hourly rate: Rs %s" % _inr(result["hourly_rate"]))
        lines.append("Overtime rate/hr: Rs %s" % _inr(result["ot_rate_per_hour"]))
        lines.append("Overtime pay: Rs %s" % _inr(result["ot_pay"]))
        lines.append("Total pay: Rs %s" % _inr(result["total_pay"]))
        lines.append("")
        for w in result["warnings"]:
            lines.append("Warning: " + w)
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
