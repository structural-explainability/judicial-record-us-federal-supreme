"""parse_utils.py - Generic parsing helpers."""



from typing import Any


def require_dict(value: Any, *, source_name: str) -> dict[str, Any]:
    """Return value as a dictionary or raise an error.

    Args:
        value: Parsed value.
        source_name: Human-readable source name.

    Returns:
        Dictionary value.

    Raises:
        ValueError: If value is not a dictionary.
    """
    if not isinstance(value, dict):
        raise ValueError(f"{source_name} must be a JSON object.")

    return value


def require_list(value: Any, *, source_name: str) -> list[Any]:
    """Return value as a list or raise an error.

    Args:
        value: Parsed value.
        source_name: Human-readable source name.

    Returns:
        List value.

    Raises:
        ValueError: If value is not a list.
    """
    if not isinstance(value, list):
        raise ValueError(f"{source_name} must be a JSON array.")

    return value


def require_string(value: Any, *, source_name: str) -> str:
    """Return value as a non-empty string or raise an error.

    Args:
        value: Parsed value.
        source_name: Human-readable source name.

    Returns:
        Non-empty string.

    Raises:
        ValueError: If value is not a non-empty string.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{source_name} must be a non-empty string.")

    return value.strip()


def require_optional_string(value: Any, *, source_name: str) -> str | None:
    """Return value as an optional string or raise an error.

    Args:
        value: Parsed value.
        source_name: Human-readable source name.

    Returns:
        String, or None.

    Raises:
        ValueError: If value is neither None nor a string.
    """
    if value is None:
        return None

    if not isinstance(value, str):
        raise ValueError(f"{source_name} must be a string or null.")

    stripped = value.strip()
    if not stripped:
        return None

    return stripped


def require_key(
    data: dict[str, Any],
    key: str,
    *,
    source_name: str,
) -> Any:
    """Return a required key value from a dictionary.

    Args:
        data: Source dictionary.
        key: Required key.
        source_name: Human-readable source name.

    Returns:
        Value for the required key.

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
    """Return a required non-empty string key value.

    Args:
        data: Source dictionary.
        key: Required key.
        source_name: Human-readable source name.

    Returns:
        Non-empty string.

    Raises:
        ValueError: If the key is missing or invalid.
    """
    value = require_key(data, key, source_name=source_name)
    return require_string(value, source_name=f"{source_name}.{key}")


def require_list_key(
    data: dict[str, Any],
    key: str,
    *,
    source_name: str,
) -> list[Any]:
    """Return a required list key value.

    Args:
        data: Source dictionary.
        key: Required key.
        source_name: Human-readable source name.

    Returns:
        List value.

    Raises:
        ValueError: If the key is missing or invalid.
    """
    value = require_key(data, key, source_name=source_name)
    return require_list(value, source_name=f"{source_name}.{key}")
