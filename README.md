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

# record spending
python3 credit_ledger.py spend databricks 12.5
```

`report` sorts live credits by expiry, flags anything expiring within
30 days, and pushes expired credits to the bottom. The ledger lives in
`~/.llm-credits.json` by default (`--file` to override).

## Tests

```bash
python3 -m pytest tests/
```

## License

MIT
