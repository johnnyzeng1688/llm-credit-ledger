#!/usr/bin/env python3
"""Track free LLM API credits across providers and burn expiring ones first.

Many providers hand out one-time free credits with different expiry dates.
This tiny stdlib-only CLI keeps a JSON ledger and tells you which credit
to spend first so nothing expires unused.
"""
import argparse, json, sys
from datetime import date
from pathlib import Path

DEFAULT_FILE = Path.home() / ".llm-credits.json"

def load(path):
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))

def save(path, rows):
    path.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")

def days_left(row, today=None):
    today = today or date.today()
    return (date.fromisoformat(row["expires"]) - today).days

def burn_order(rows, today=None):
    """Credits with balance left, soonest expiry first; expired ones last."""
    live = [r for r in rows if r["balance"] > 0]
    return sorted(live, key=lambda r: (days_left(r, today) < 0, days_left(r, today)))

def expiring_within(rows, days, today=None):
    """Live, unexpired credits expiring within `days` days, soonest first."""
    return [r for r in burn_order(rows, today) if 0 <= days_left(r, today) <= days]

def spend(rows, provider, amount, today=None):
    """Deduct from the provider's soonest-expiring live credit.

    Returns the row charged, or None if the provider has no live credit.
    Spending soonest-expiry-first is the whole point of the ledger, so
    insertion order must not decide which row is hit.
    """
    for row in burn_order(rows, today):
        if row["provider"] == provider and days_left(row, today) >= 0:
            row["balance"] = round(row["balance"] - amount, 6)
            return row
    return None

def cmd_add(args):
    try:
        date.fromisoformat(args.expires)
    except ValueError:
        sys.exit(f"invalid --expires date: {args.expires} (want YYYY-MM-DD)")
    if args.amount <= 0:
        sys.exit("amount must be positive")
    rows = load(args.file)
    rows.append({"provider": args.provider, "model": args.model,
                 "balance": args.amount, "unit": args.unit,
                 "expires": args.expires})
    save(args.file, rows)
    print(f"added {args.provider} {args.amount}{args.unit} expires {args.expires}")

def cmd_report(args):
    rows = burn_order(load(args.file))
    if args.within is not None:
        rows = expiring_within(rows, args.within)
    if args.json:
        print(json.dumps([{**r, "days_left": days_left(r)} for r in rows],
                         indent=2, ensure_ascii=False))
        return
    if not rows:
        print("no credits with balance"); return
    for r in rows:
        d = days_left(r)
        flag = "EXPIRED" if d < 0 else (f"!! <={args.warn_days}d" if d <= args.warn_days else "")
        print(f"{r['provider']:<16} {r['model']:<28} {r['balance']:>10}{r['unit']}  "
              f"expires {r['expires']} ({d}d) {flag}")

def cmd_spend(args):
    if args.amount <= 0:
        sys.exit("amount must be positive")
    rows = load(args.file)
    row = spend(rows, args.provider, args.amount)
    if row is None:
        sys.exit(f"no live credit for {args.provider}")
    save(args.file, rows)
    print(f"{args.provider} balance now {row['balance']}{row['unit']} "
          f"(credit expiring {row['expires']})")

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--file", type=Path, default=DEFAULT_FILE)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="record a credit"); a.set_defaults(fn=cmd_add)
    a.add_argument("provider"); a.add_argument("model")
    a.add_argument("amount", type=float); a.add_argument("--unit", default="$")
    a.add_argument("--expires", required=True, help="YYYY-MM-DD")
    r = sub.add_parser("report", help="show burn order, soonest expiry first")
    r.set_defaults(fn=cmd_report)
    r.add_argument("--within", type=int, default=None,
                   help="only credits expiring within N days")
    r.add_argument("--warn-days", type=int, default=30,
                   help="flag credits expiring within N days (default 30)")
    r.add_argument("--json", action="store_true", help="machine-readable output")
    s = sub.add_parser("spend", help="record spending, soonest-expiring credit first")
    s.set_defaults(fn=cmd_spend)
    s.add_argument("provider"); s.add_argument("amount", type=float)
    args = p.parse_args(argv)
    args.fn(args)

if __name__ == "__main__":
    main()
