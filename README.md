# Overtime Calculator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Monthly ordinary wages + overtime hours -> overtime pay at the statutory double rate, with the rule and its source shown.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- Factories Act 1948, s.59: a factory worker working more than 9 hours in a day or 48 hours in a week is entitled to overtime wages at **twice the ordinary rate of wages**. "Ordinary rate" = basic wages plus allowances (including the cash equivalent of concessional-sale benefits), excluding bonus and overtime wages (s.59(2)); Supreme Court, 19 Jan 2026, *Union of India v Heavy Vehicles Factory Employees' Union*: all allowances count.
- Overtime cap: 50 hours per quarter (Factories Act s.64 / state rules) unless the state grants an exemption — flagged, not enforced.
- Delhi Shops & Establishments Act 1954 s.8, Karnataka Shops & Commercial Establishments Act 1961 s.8, Tamil Nadu Act 1947 s.31 and Punjab Act 1958 s.7(2) also prescribe double rate. Some states / contract regimes differ — so the multiplier is a user-adjustable input defaulting to 2.0.
- Hourly rate = monthly ordinary wages / 26 working days / 8 hours per day (standard convention; both divisors are adjustable inputs).
- Formula: OT pay = (monthly wages / 26 / 8) x multiplier x OT hours; total pay = monthly wages + OT pay.

Sources (11 Nov 2026 search): indiankanoon.org (Factories Act s.59 text; Punjab Act s.7(2)), ezhrm.in (s.59 + 19 Jan 2026 SC ruling + 50-hr cap), bcpassociates.com (Karnataka s.8, Tamil Nadu s.31), advocategandhi.com (Delhi S&E Act s.8, s.64 cap), parishrama.com (Karnataka 50-hr cap).