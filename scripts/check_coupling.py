#!/usr/bin/env python3
"""Fails when cargo-coupling grades the workspace below A.

cargo-coupling never gives an A to a project with fewer than 10 internal
couplings, however clean it is. Until the workspace reaches that size, this
instead fails on any medium or worse issue, which is what would cost it the A.
"""

import json
import subprocess
import sys

MIN_COUPLINGS_FOR_A = 10


def gate(internal_couplings):
    """Returns the `cargo coupling --check` options for a workspace of this size."""
    if internal_couplings < MIN_COUPLINGS_FOR_A:
        return ["--min-grade=B", "--fail-on=medium"]
    return ["--min-grade=A"]


def main():
    report = subprocess.run(["cargo", "coupling", "--json", "."], stdout=subprocess.PIPE, check=True).stdout
    internal_couplings = json.loads(report)["summary"]["internal_couplings"]
    options = gate(internal_couplings)
    print(f"{internal_couplings} internal couplings; checking with {' '.join(options)}", flush=True)
    sys.exit(subprocess.run(["cargo", "coupling", "--check", *options, "."]).returncode)


if __name__ == "__main__":
    main()
