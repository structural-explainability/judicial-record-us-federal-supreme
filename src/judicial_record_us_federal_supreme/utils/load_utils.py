"""load_utils.py - Generic loading helpers."""

import json
from pathlib import Path
import tomllib
from typing import Any

JsonObject = dict[str, Any]
TomlObject = dict[str, Any]


def load_fallback_version(repo_dir: Path) -> str:
    """Load the stable fallback version from pyproject.toml.

    Args:
        repo_dir: Repository root.

    Returns:
        Fallback version string.

    Raises:
        FileNotFoundError: If pyproject.toml is missing.
        ValueError: If fallback-version is missing or invalid.
    """
    pyproject_path = repo_dir / "pyproject.toml"
    data = load_toml(pyproject_path)

    try:
        version = data["tool"]["hatch"]["version"]["fallback-version"]
    except KeyError as exc:
        raise ValueError(
            "pyproject.toml does not define [tool.hatch.version] fallback-version."
        ) from exc

    if not isinstance(version, str) or not version.strip():
        raise ValueError("fallback-version must be a non-empty string.")

    return version.strip()


def load_json(path: Path) -> JsonObject:
    """Load and return JSON object data from the specified path.

    Args:
        path: JSON file path.

    Returns:
        Parsed JSON object.

    Raises:
        FileNotFoundError: If the path does not exist.
        ValueError: If the JSON value is not an object.
        ValueError: If the JSON file is invalid.
    """
    data = load_json_value(path)

    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path}")

    return data


def load_json_array(path: Path) -> list[Any]:
    """Load and return JSON array data from the specified path.

    Args:
        path: JSON file path.

    Returns:
        Parsed JSON array.

    Raises:
        FileNotFoundError: If the path does not exist.
        ValueError: If the JSON value is not an array.
        ValueError: If the JSON file is invalid.
    """
    data = load_json_value(path)

    if not isinstance(data, list):
        raise ValueError(f"Expected JSON array in {path}")

    return data


def load_json_value(path: Path) -> Any:
    """Load and return any JSON value from the specified path.

    Args:
        path: JSON file path.

    Returns:
        Parsed JSON value.

    Raises:
        FileNotFoundError: If the path does not exist.
        ValueError: If the JSON file is invalid.
    """
    require_existing_file(path, label="JSON file")

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def load_text(path: Path) -> str:
    """Load text from the specified path.

    Args:
        path: Text file path.

    Returns:
        File contents.

    Raises:
        FileNotFoundError: If the path does not exist.
        IsADirectoryError: If the path exists but is not a file.
    """
    require_existing_file(path, label="text file")
    return path.read_text(encoding="utf-8")


def load_toml(path: Path) -> TomlObject:
    """Load and return TOML object data from the specified path.

    Args:
        path: TOML file path.

    Returns:
        Parsed TOML object.

    Raises:
        FileNotFoundError: If the path does not exist.
        IsADirectoryError: If the path exists but is not a file.
        ValueError: If the TOML file is invalid.
        ValueError: If the TOML value is not an object.
    """
    data = load_toml_value(path)

    if not isinstance(data, dict):
        raise ValueError(f"Expected TOML object in {path}")

    return data


def load_toml_array(path: Path, key: str) -> list[Any]:
    """Load a TOML file and return a required top-level array.

    This is useful for curated files that use repeated TOML tables, such as:

    [[claims]]
    id = "CLAIM.EXAMPLE.001"

    Args:
        path: TOML file path.
        key: Required top-level key.

    Returns:
        TOML array value.

    Raises:
        ValueError: If the key is missing or is not an array.
    """
    data = load_toml(path)
    value = require_key(data, key, source_name=str(path))

    if not isinstance(value, list):
        raise ValueError(f"Expected TOML array at {path}:{key}")

    return value


def load_toml_table(path: Path, key: str) -> TomlObject:
    """Load a TOML file and return a required top-level table.

    Args:
        path: TOML file path.
        key: Required top-level key.

    Returns:
        TOML table value.

    Raises:
        ValueError: If the key is missing or is not a table.
    """
    data = load_toml(path)
    value = require_key(data, key, source_name=str(path))

    if not isinstance(value, dict):
        raise ValueError(f"Expected TOML table at {path}:{key}")

    return value


def load_toml_value(path: Path) -> TomlObject:
    """Load and return parsed TOML data.

    Args:
        path: TOML file path.

    Returns:
        Parsed TOML object.

    Raises:
        FileNotFoundError: If the path does not exist.
        IsADirectoryError: If the path exists but is not a file.
        ValueError: If the TOML file is invalid.
    """
    require_existing_file(path, label="TOML file")

    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"Invalid TOML in {path}: {exc}") from exc


def require_key(
    data: dict[str, Any],
    key: str,
    *,
    source_name: str,
) -> Any:
    """Return a required mapping value.

    Args:
        data: Mapping to inspect.
        key: Required key.
        source_name: Human-readable source name.

    Returns:
        Value stored at key.

    Raises:
        ValueError: If the key is missing.
    """
    if key not in data:
        raise ValueError(f"{source_name} is missing required key: {key}")

    return data[key]


def require_string_key(
    data: dict[str, Any],
    key: str,
    *,
    source_name: str,
) -> str:
    """Return a required non-empty string mapping value.

    Args:
        data: Mapping to inspect.
        key: Required key.
        source_name: Human-readable source name.

    Returns:
        Non-empty string value.

    Raises:
        ValueError: If the key is missing or invalid.
    """
    value = require_key(data, key, source_name=source_name)

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{source_name}.{key} must be a non-empty string.")

    return value.strip()


def require_existing_file(path: Path, *, label: str) -> Path:
    """Return path if it exists and is a file.

    Args:
        path: File path.
        label: Human-readable label.

    Returns:
        File path.

    Raises:
        FileNotFoundError: If the path does not exist.
        IsADirectoryError: If the path exists but is not a file.
    """
    if not path.exists():
        raise FileNotFoundError(f"Missing {label}: {path}")

    if not path.is_file():
        raise IsADirectoryError(f"{label} is not a file: {path}")

    return path
