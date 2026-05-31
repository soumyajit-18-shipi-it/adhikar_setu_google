from __future__ import annotations

import os
from pathlib import Path


_LOADED = False


def _parse_env_file(file_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not file_path.exists():
        return values

    for raw_line in file_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value

    return values


def load_environment() -> None:
    global _LOADED
    if _LOADED:
        return

    repo_root = Path(__file__).resolve().parents[3]
    backend_root = repo_root / "backend"
    candidate_files = [
        repo_root / ".env",
        repo_root / ".env.local",
        backend_root / ".env",
        backend_root / ".env.local",
    ]

    original_env = set(os.environ.keys())
    for file_path in candidate_files:
        for key, value in _parse_env_file(file_path).items():
            if key not in original_env:
                os.environ[key] = value

    _LOADED = True


load_environment()