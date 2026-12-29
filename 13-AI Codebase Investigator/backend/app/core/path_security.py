from pathlib import Path


def normalize_and_validate_path(base_dir: str, user_path: str) -> str:
    base = Path(base_dir).resolve()
    target = (base / user_path).resolve()
    try:
        target.relative_to(base)
    except ValueError:
        raise ValueError("Path traversal detected.")
    return str(target)
