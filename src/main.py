"""
main.py
-------
Entry point for the Network Segmentation Validation and Testing Framework.

Usage:
    python3 main.py --policy ../config/policy.yaml --output ../reports/report.html
"""

import argparse
import os
import sys
import json
import datetime

from validator import run_validation
from report import print_console_summary, generate_html_report


def main():
    parser = argparse.ArgumentParser(
        description="Network Segmentation Validation and Testing Framework"
    )
    parser.add_argument(
        "--policy", default="../config/policy.yaml",
        help="Path to the policy YAML file (default: ../config/policy.yaml)"
    )
    parser.add_argument(
        "--output", default="../reports/report.html",
        help="Path to write the HTML report (default: ../reports/report.html)"
    )
    parser.add_argument(
        "--log", default="../logs/results.json",
        help="Path to write raw JSON results for auditing (default: ../logs/results.json)"
    )
    args = parser.parse_args()

    if not os.path.exists(args.policy):
        print(f"ERROR: policy file not found at {args.policy}")
        sys.exit(1)

    print("Running network segmentation validation...")
    print(f"Policy file: {args.policy}\n")

    results = run_validation(args.policy)

    print_console_summary(results)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    generate_html_report(results, args.output)
    print(f"HTML report written to: {args.output}")

    os.makedirs(os.path.dirname(args.log), exist_ok=True)
    log_entry = {
        "run_timestamp": datetime.datetime.now().isoformat(),
        "results": results,
    }
    with open(args.log, "w") as f:
        json.dump(log_entry, f, indent=2)
    print(f"Raw audit log (JSON) written to: {args.log}")


if __name__ == "__main__":
    main()
