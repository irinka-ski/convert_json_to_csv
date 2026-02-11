"""CLI utility for converting JSON files to CSV files."""

from __future__ import annotations

import argparse
import csv
import json
from glob import glob
from pathlib import Path
from typing import Any


Primitive = str | int | float | bool | None


def _serialize_value(value: Any) -> Primitive:
    """Convert nested JSON values to a CSV-safe representation."""
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return json.dumps(value, ensure_ascii=False)


def _collect_headers(rows: list[dict[str, Any]]) -> list[str]:
    """Collect headers while preserving first-seen order."""
    headers: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row.keys():
            if key not in seen:
                seen.add(key)
                headers.append(key)
    return headers


def convert_json_to_csv(input_path: Path, output_path: Path) -> None:
    """Convert JSON object(s) to CSV.

    Args:
        input_path: Path to source JSON file.
        output_path: Path to destination CSV file.

    Raises:
        ValueError: If JSON root is not an object or a list of objects.
    """
    with input_path.open("r", encoding="utf-8") as input_file:
        data = json.load(input_file)

    if isinstance(data, dict):
        rows: list[dict[str, Any]] = [data]
    elif isinstance(data, list):
        if any(not isinstance(item, dict) for item in data):
            raise ValueError("Each array element must be a JSON object")
        rows = data
    else:
        raise ValueError("JSON root element must be an object or an array of objects")

    if any(not isinstance(item, dict) for item in rows):
        raise ValueError("Each array element must be a JSON object")

    headers = _collect_headers(rows)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            serialized = {key: _serialize_value(row.get(key)) for key in headers}
            writer.writerow(serialized)




def _resolve_input_paths(input_path: Path) -> list[Path]:
    """Resolve input path, including glob patterns like data/*.json."""
    if input_path.exists():
        return [input_path]

    pattern = str(input_path)
    if not any(char in pattern for char in "*?[]"):
        raise FileNotFoundError(pattern)

    matched = sorted(Path(path) for path in glob(pattern))
    files = [path for path in matched if path.is_file()]
    if len(files) == 0:
        raise FileNotFoundError(pattern)
    return files


def _build_output_path(input_file: Path, output_path: Path, multiple_inputs: bool) -> Path:
    """Build output path for one input file."""
    if not multiple_inputs:
        return output_path

    target_dir = output_path if output_path.suffix == "" else output_path.parent
    return target_dir / f"{input_file.stem}.csv"

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Convert JSON file to CSV. "
            "Specify paths as positional arguments, with --input/--output, "
            "or via JSON config file."
        )
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to JSON config file with input/output fields",
    )
    parser.add_argument("input", nargs="?", type=Path, help="Path to source JSON file")
    parser.add_argument("output", nargs="?", type=Path, help="Path to destination CSV file")
    parser.add_argument("--input", dest="input_opt", type=Path, help="Path to source JSON file")
    parser.add_argument("--output", dest="output_opt", type=Path, help="Path to destination CSV file")
    args = parser.parse_args()

    input_path = args.input_opt or args.input
    output_path = args.output_opt or args.output

    if args.config is not None:
        with args.config.open("r", encoding="utf-8") as config_file:
            config = json.load(config_file)
        if not isinstance(config, dict):
            raise ValueError("Config file must contain a JSON object")
        config_input = config.get("input")
        config_output = config.get("output")
        if config_input is not None and input_path is None:
            input_path = Path(config_input)
        if config_output is not None and output_path is None:
            output_path = Path(config_output)

    if input_path is None or output_path is None:
        parser.error(
            "Specify both input and output paths (args, --input/--output, or --config)."
        )

    args.input = input_path
    args.output = output_path
    return args


def main() -> None:
    args = parse_args()
    try:
        input_files = _resolve_input_paths(args.input)
        multiple_inputs = len(input_files) > 1
        for input_file in input_files:
            output_file = _build_output_path(input_file, args.output, multiple_inputs)
            convert_json_to_csv(input_file, output_file)
    except FileNotFoundError as error:
        raise SystemExit(
            f"Input file not found: {args.input}. Put your JSON file at this path or update config.json."
        ) from error
    except ValueError as error:
        raise SystemExit(f"Invalid JSON structure: {error}") from error


if __name__ == "__main__":
    main()
