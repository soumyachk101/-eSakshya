import argparse
import sys

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description="Train scoring model from a CSV dataset.")
    parser.add_argument("--input", required=True, help="Path to input CSV file.")
    parser.add_argument("--out", default=None, help="Output path (unused placeholder).")
    args = parser.parse_args()

    try:
        df = pd.read_csv(args.input)
    except (FileNotFoundError, pd.errors.ParserError) as e:
        print(f"Error: could not load {args.input}: {e}", file=sys.stderr)
        sys.exit(1)

    print(df.shape)


if __name__ == "__main__":
    main()
