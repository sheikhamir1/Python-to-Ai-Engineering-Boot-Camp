import os
from typing import Generator
def discover_files(repo_path: str) -> Generator[str, None, None]:
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if not _is_excluded_dir(d)]
        for filename in files:
            filepath = os.path.join(root, filename)
            yield filepath
def _is_excluded_dir(dirname: str) -> bool:
    excluded = {
        ".git", "node_modules", "__pycache__", ".venv", "venv",
        "dist", "build", "coverage", ".idea", ".vscode", "vendor",
    }
    return dirname in excluded