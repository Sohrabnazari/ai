from __future__ import annotations
from pathlib import PurePosixPath


def normalize_repo_path(value: str) -> str:
    if not isinstance(value, str) or not value or chr(0) in value:
        raise ValueError('path must be a non-empty string without NUL')
    if value.startswith('/') or chr(92) in value or (len(value) >= 2 and value[1] == ':'):
        raise ValueError('path must be a repository-relative POSIX path')
    parts = value.split('/')
    if any(part in ('', '.', '..') for part in parts):
        raise ValueError('path contains an empty, current, or parent segment')
    normalized = PurePosixPath(*parts).as_posix()
    if normalized in ('', '.'):
        raise ValueError('path must identify a repository entry')
    return normalized


def paths_overlap(left: str, right: str) -> bool:
    left_parts = normalize_repo_path(left).split('/')
    right_parts = normalize_repo_path(right).split('/')
    shared = min(len(left_parts), len(right_parts))
    return left_parts[:shared] == right_parts[:shared]


def claims_conflict(existing_mode: str, existing_paths: list[str], requested_mode: str, requested_paths: list[str]) -> bool:
    if existing_mode not in {'shared_read', 'exclusive_write'} or requested_mode not in {'shared_read', 'exclusive_write'}:
        raise ValueError('unknown ownership access mode')
    for existing in existing_paths:
        for requested in requested_paths:
            if paths_overlap(existing, requested) and (existing_mode == 'exclusive_write' or requested_mode == 'exclusive_write'):
                return True
    return False
