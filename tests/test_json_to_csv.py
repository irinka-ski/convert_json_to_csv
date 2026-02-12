import csv
import json
import subprocess
from pathlib import Path

import pytest

from json_to_csv import convert_json_to_csv


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_convert_json_to_csv_success(tmp_path: Path) -> None:
    input_path = tmp_path / "input.json"
    output_path = tmp_path / "result" / "output.csv"

    payload = [
        {"id": 1, "name": "Alice", "tags": ["admin", "dev"]},
        {"id": 2, "name": "Bob", "active": True},
    ]
    input_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    convert_json_to_csv(input_path, output_path)

    rows = read_csv(output_path)
    assert rows == [
        {"id": "1", "name": "Alice", "tags": '["admin", "dev"]', "active": ""},
        {"id": "2", "name": "Bob", "tags": "", "active": "True"},
    ]


def test_convert_json_to_csv_object_root_uses_nested_object_list(tmp_path: Path) -> None:
    input_path = tmp_path / "input.json"
    output_path = tmp_path / "output.csv"

    input_path.write_text(
        json.dumps(
            {
                "source": "crm",
                "items": [
                    {"id": 1, "user": {"name": "Alice"}},
                    {"id": 2, "user": {"name": "Bob"}},
                ],
            }
        ),
        encoding="utf-8",
    )

    convert_json_to_csv(input_path, output_path)

    rows = read_csv(output_path)
    assert rows == [
        {"source": "crm", "id": "1", "user.name": "Alice"},
        {"source": "crm", "id": "2", "user.name": "Bob"},
    ]


def test_convert_json_to_csv_requires_object_items(tmp_path: Path) -> None:
    input_path = tmp_path / "input.json"
    output_path = tmp_path / "output.csv"

    input_path.write_text(json.dumps([{"id": 1}, 2]), encoding="utf-8")

    with pytest.raises(ValueError, match="array element"):
        convert_json_to_csv(input_path, output_path)


def test_cli_named_paths(tmp_path: Path) -> None:
    input_path = tmp_path / "input.json"
    output_path = tmp_path / "nested" / "output.csv"
    input_path.write_text(json.dumps([{"id": 1, "name": "Alice"}]), encoding="utf-8")

    result = subprocess.run(
        [
            "python",
            "json_to_csv.py",
            "--input",
            str(input_path),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    rows = read_csv(output_path)
    assert rows == [{"id": "1", "name": "Alice"}]


def test_cli_config_file(tmp_path: Path) -> None:
    input_path = tmp_path / "input.json"
    output_path = tmp_path / "from_config" / "output.csv"
    config_path = tmp_path / "config.json"

    input_path.write_text(json.dumps([{"id": 10, "name": "Config"}]), encoding="utf-8")
    config_path.write_text(
        json.dumps({"input": str(input_path), "output": str(output_path)}),
        encoding="utf-8",
    )

    result = subprocess.run(
        ["python", "json_to_csv.py", "--config", str(config_path)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    rows = read_csv(output_path)
    assert rows == [{"id": "10", "name": "Config"}]


def test_cli_missing_input_file_has_clear_message(tmp_path: Path) -> None:
    output_path = tmp_path / "out" / "output.csv"
    config_path = tmp_path / "config.json"
    missing_input = tmp_path / "missing.json"
    config_path.write_text(
        json.dumps({"input": str(missing_input), "output": str(output_path)}),
        encoding="utf-8",
    )

    result = subprocess.run(
        ["python", "json_to_csv.py", "--config", str(config_path)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "Input file not found" in result.stderr


def test_cli_config_glob_input_file(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    input_path = data_dir / "orders_2026.json"
    output_path = tmp_path / "out" / "output.csv"
    config_path = tmp_path / "config.json"

    input_path.write_text(json.dumps([{"id": 7, "name": "AnyFileName"}]), encoding="utf-8")
    config_path.write_text(
        json.dumps({"input": str(data_dir / "*.json"), "output": str(output_path)}),
        encoding="utf-8",
    )

    result = subprocess.run(
        ["python", "json_to_csv.py", "--config", str(config_path)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    rows = read_csv(output_path.parent / "orders_2026.csv")
    assert rows == [{"id": "7", "name": "AnyFileName"}]


def test_cli_config_glob_multiple_files_processes_all(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    output_path = tmp_path / "out" / "output.csv"
    config_path = tmp_path / "config.json"

    (data_dir / "a.json").write_text(json.dumps([{"id": 1}]), encoding="utf-8")
    (data_dir / "b.json").write_text(json.dumps([{"id": 2}]), encoding="utf-8")
    config_path.write_text(
        json.dumps({"input": str(data_dir / "*.json"), "output": str(output_path)}),
        encoding="utf-8",
    )

    result = subprocess.run(
        ["python", "json_to_csv.py", "--config", str(config_path)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    rows_a = read_csv(output_path.parent / "a.csv")
    rows_b = read_csv(output_path.parent / "b.csv")
    assert rows_a == [{"id": "1"}]
    assert rows_b == [{"id": "2"}]
