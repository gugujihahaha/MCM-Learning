# -*- coding: utf-8 -*-
"""pyahp.__main__

CLI entry point: ``python -m pyahp -f model.json``
"""

from __future__ import annotations

import argparse
import json
import sys

from pyahp import parse


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Solver for Analytic Hierarchy Process (AHP) models.',
    )
    parser.add_argument(
        '-f', '--file', metavar='FILE', type=str, nargs='+', required=True,
        help='JSON model file(s) for the Analytic Hierarchy Process',
    )
    return parser.parse_args()


def print_priorities(alternatives: list[str], priorities: list[float]) -> None:
    """Pretty-print alternatives and their priorities."""
    print('\tResults:')
    for alt, pr in zip(alternatives, priorities):
        print(f'\t\t{alt}: {pr:.4f}')


def main() -> None:
    """Parse models from JSON files, compute priorities, and print results."""
    args = parse_args()

    for filepath in args.file:
        try:
            with open(filepath, encoding='utf-8') as f:
                model = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as err:
            print(f'[-] {filepath}: {err}', file=sys.stderr)
            continue

        print(f'[+] {model.get("name", filepath)}')
        try:
            ahp_model = parse(model)
            print(f'\tMethod: {model["method"]}')
            print_priorities(model['alternatives'], ahp_model.get_priorities())
        except Exception as err:
            print(f'\t[-] {err.__class__.__name__}: {err}')


if __name__ == '__main__':
    main()
