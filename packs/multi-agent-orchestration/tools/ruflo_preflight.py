#!/usr/bin/env python3
"""Read-only Ruflo host-integration surface inventory for the current repository.

It checks executable presence and selected project config paths only. It does not invoke
npx, install packages, parse configuration contents, or modify provider settings.
"""
import argparse
import json
import shutil
from pathlib import Path

CONFIG_PATHS = (
    ".claude/settings.json",
    ".mcp.json",
    ".codex/config.toml",
    ".cursor/mcp.json",
    "AGENTS.md",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Repository path (default: current directory)")
    args = parser.parse_args()
    repo = Path(args.repo).expanduser().resolve()
    paths = {name: (repo / name).is_file() for name in CONFIG_PATHS}
    executables = {name: shutil.which(name) is not None for name in ("node", "npm", "npx")}
    report = {
        "tool": "ruflo-sandbox-preflight",
        "mode": "read-only",
        "repository": str(repo),
        "node_toolchain": executables,
        "project_integration_surfaces": paths,
        "npx_would_be_invoked": False,
        "configuration_contents_read": False,
        "files_modified": False,
        "status": "review-required",
        "limitations": [
            "This inventory does not establish Ruflo compatibility or safety.",
            "Do not run an installer or enable hooks in a personal/global provider profile.",
            "Any runtime test must use a disposable account, repository, and isolated environment.",
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
