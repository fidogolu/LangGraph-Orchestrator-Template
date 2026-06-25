# utils/cli.py
"""Command-line interface argument parser."""

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    """
    Parse and validate command-line arguments.

    Validates that the input file exists before launching the pipeline.
    Exits with a clear error message if the file is not found.

    Returns:
        Namespace with input and output path arguments.
    """
    parser = argparse.ArgumentParser(
        description="LangGraph Orchestrator — Generic pipeline runner."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("input.json"),
        help="Path to the input file (default: input.json)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output.json"),
        help="Path to the output file (default: output.json)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose/debug logging",
    )

    args = parser.parse_args()

    if not args.input.exists():
        parser.error(f"Input file not found: {args.input}")

    return args
