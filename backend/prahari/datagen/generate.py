"""CLI skeleton for the Prahari synthetic dataset generator — 04-DATA-SPEC.md §3.

Only account generation is wired up in this milestone. `--days` and `--label-noise` are
accepted for forward compatibility with the full generator (transactions, topologies, label
noise — H2-H6 scope) but are currently only stored, never acted on. Passing them must not
crash the script.
"""

import argparse
from pathlib import Path

from prahari.datagen.population import generate_accounts


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for `python -m prahari.datagen.generate`."""
    parser = argparse.ArgumentParser(description="Generate the Prahari synthetic dataset.")
    parser.add_argument("--accounts", type=int, required=True, help="Number of accounts.")
    parser.add_argument("--seed", type=int, required=True, help="RNG seed, for reproducibility.")
    parser.add_argument("--out", type=Path, required=True, help="Output CSV path.")
    parser.add_argument("--mule-fraction", type=float, default=0.04)
    parser.add_argument("--victim-fraction", type=float, default=0.08)
    parser.add_argument("--merchant-fraction", type=float, default=0.06)
    # Forward-compatible flags for the full generator (H2-H6). Not used yet in this milestone.
    parser.add_argument("--days", type=int, default=90, help="Not used yet — no txn generation.")
    parser.add_argument("--label-noise", type=float, default=0.02, help="Not used yet.")
    return parser


def main() -> None:
    """Generate accounts only and write them to `--out` as CSV."""
    args = build_parser().parse_args()

    accounts = generate_accounts(
        n=args.accounts,
        seed=args.seed,
        mule_fraction=args.mule_fraction,
        victim_fraction=args.victim_fraction,
        merchant_fraction=args.merchant_fraction,
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    accounts.to_csv(args.out, index=False)
    print(f"Wrote {len(accounts)} accounts to {args.out}")


if __name__ == "__main__":
    main()
