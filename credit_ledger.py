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

def cmd_add(args):
    rows = load(args.file)
    rows.append({"provider": args.provider, "model": args.model,
                 "balance": args.amount, "unit": args.unit,
                 "expires": args.expires})
    save(args.file, rows)
    print(f"added {args.provider} {args.amount}{args.unit} expires {args.expires}")

def cmd_report(args):
    rows = burn_order(load(args.file))
    if not rows:
        print("no credits with balance"); return
    for r in rows:
        d = days_left(r)
        flag = "EXPIRED" if d < 0 else ("!! <=30d" if d <= 30 else "")
        print(f"{r['provider']:<16} {r['model']:<28} {r['balance']:>10}{r['unit']}  "
              f"expires {r['expires']} ({d}d) {flag}")

def cmd_spend(args):
    rows = load(args.file)
    for r in rows:
        if r["provider"] == args.provider and r["balance"] > 0:
            r["balance"] = round(r["balance"] - args.amount, 6)
            save(args.file, rows)
            print(f"{args.provider} balance now {r['balance']}{r['unit']}")
            return
    sys.exit(f"no live credit for {args.provider}")

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--file", type=Path, default=DEFAULT_FILE)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.set_defaults(fn=cmd_add)
    a.add_argument("provider"); a.add_argument("model")
    a.add_argument("amount", type=float); a.add_argument("--unit", default="$")
    a.add_argument("--expires", required=True, help="YYYY-MM-DD")
    r = sub.add_parser("report"); r.set_defaults(fn=cmd_report)
    s = sub.add_parser("spend"); s.set_defaults(fn=cmd_spend)
    s.add_argument("provider"); s.add_argument("amount", type=float)
    args = p.parse_args(argv)
    args.fn(args)

if __name__ == "__main__":
    main()
