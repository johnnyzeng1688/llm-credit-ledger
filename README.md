# llm-credit-ledger

Track free LLM API credits across providers and burn the ones expiring
soonest first, so one-time trial credits never go to waste.

Providers hand out free credits with wildly different expiry dates — some
last 28 days, some a year. This is a tiny stdlib-only Python CLI that keeps
a JSON ledger and always shows you the right burn order.

## Usage

```bash
# record a credit
python3 credit_ledger.py add databricks claude-opus 400 --expires 2027-01-27
python3 credit_ledger.py add e2b sandbox 100 --expires 2028-01-01

# what should I burn first?
python3 credit_ledger.py report

# record spending (deducts from the soonest-expiring credit first)
python3 credit_ledger.py spend databricks 12.5

# only what expires in the next 30 days, as JSON for scripts/cron
python3 credit_ledger.py report --within 30 --json
```

Example `report` output:

```text
databricks       claude-opus                       400.0$  expires 2027-01-27 (27d) !! <=30d
e2b              sandbox                           100.0$  expires 2028-01-01 (366d)
```

`report` sorts live credits by expiry, flags anything expiring within
30 days (`--warn-days` to change), and pushes expired credits to the
bottom. `spend` always charges the soonest-expiring live credit for
that provider, never an expired one. The ledger lives in
`~/.llm-credits.json` by default (`--file` to override).

## Tests

```bash
python3 -m pytest tests/
```

## License

MIT
