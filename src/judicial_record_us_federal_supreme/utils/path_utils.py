"""path_utils.py - Generic path helpers."""

from pathlib import Path


def find_repo_root(repo_root: Path | str | None = None) -> Path:
    """Return the repository root.

    Args:
        repo_root: Explicit repository root, or None to search upward.

    Returns:
        Repository root path.

    Raises:
        FileNotFoundError: If no repository root can be found.
    """
    if repo_root is not None:
        return Path(repo_root).resolve()

    current = Path.cwd().resolve()

    for candidate in [current, *current.parents]:
        if (candidate / "pyproject.toml").is_file() and (
            candidate / "MANIFEST.toml"
        ).is_file():
            return candidate

    raise FileNotFoundError(
        "Could not find repository root. Expected pyproject.toml and "
        "MANIFEST.toml in the same directory."
    )


def require_directory(path: Path, *, label: str) -> Path:
    """Return a directory path or raise an error.

    Args:
        path: Directory path.
        label: Human-readable path label.

    Returns:
        Directory path.

    Raises:
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the path exists but is not a directory.
    """
    if not path.exists():
        raise FileNotFoundError(f"Missing {label}: {path}")

    if not path.is_dir():
        raise NotADirectoryError(f"{label} is not a directory: {path}")

    return path


def require_file(path: Path, *, label: str) -> Path:
    """Return a file path or raise an error.

    Args:
        path: File path.
        label: Human-readable path label.

    Returns:
        File path.

    Raises:
        FileNotFoundError: If the file does not exist.
        IsADirectoryError: If the path exists but is not a file.
    """
    if not path.exists():
        raise FileNotFoundError(f"Missing {label}: {path}")

    if not path.is_file():
        raise IsADirectoryError(f"{label} is not a file: {path}")

    return path
