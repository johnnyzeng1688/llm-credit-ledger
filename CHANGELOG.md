# Changelog

## Unreleased
- `spend` now deducts from the soonest-expiring live credit for a
  provider instead of the first one recorded, and refuses expired
  credits.
- `report --within N` lists only credits expiring within N days;
  `report --json` emits machine-readable output with `days_left`;
  `--warn-days` adjusts the warning threshold.
- `add`/`spend` validate dates and positive amounts.
- CI runs the test suite on Python 3.10 and 3.12.

## 0.1.0 — 2026-12-30
- Initial release: `add`, `report` (burn order by expiry), `spend`.
