"""User-owned action tags: load, validate, add and remove. Standard library only.

The built-in catalog (registry/action-tags.json) is reviewed and small. A user file overlays it so anyone can add
tags for any kind of work without a pull request. Only the user file is ever written.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
SKILL_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
SOURCE_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")
LIST_FIELDS = ("packs", "skills", "gaps")
PROVIDES = ("bots", "agents", "skills")


class TagError(ValueError):
    pass


def user_path(explicit: str | os.PathLike | None = None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    env = os.environ.get("AI_KIT_TAGS_FILE")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".config" / "ai-kit" / "action-tags.json"


def validate(tag: dict) -> dict:
    """Return a normalised tag or raise TagError. Unknown packs are checked at install time, not here."""
    if not isinstance(tag, dict):
        raise TagError("a tag must be an object")
    tag_id = tag.get("id")
    if not isinstance(tag_id, str) or not ID_RE.match(tag_id):
        raise TagError("tag id must match [a-z0-9][a-z0-9-]{0,39}")
    out = {"id": tag_id, "name": str(tag.get("name") or tag_id)[:80], "domain": str(tag.get("domain") or "custom")[:40],
           "status": str(tag.get("status") or "custom")[:20]}
    for field in LIST_FIELDS:
        values = tag.get(field, [])
        if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
            raise TagError(f"{field} must be a list of non-empty strings")
        out[field] = list(dict.fromkeys(v.strip() for v in values))
    for name in out["packs"] + out["skills"]:
        if not SKILL_RE.match(name):
            raise TagError(f"not a valid pack or skill name: {name}")
    external = tag.get("external", [])
    if not isinstance(external, list):
        raise TagError("external must be a list")
    clean = []
    for item in external:
        if not (isinstance(item, dict) and SOURCE_RE.match(str(item.get("source", ""))) and SKILL_RE.match(str(item.get("skill", "")))):
            raise TagError("each external item needs source (owner/repo) and skill")
        clean.append({"source": item["source"], "skill": item["skill"]})
    out["external"] = clean
    provides = tag.get("provides", {})
    if not isinstance(provides, dict) or set(provides) - set(PROVIDES):
        raise TagError("provides may only hold bots, agents, skills")
    out["provides"] = {}
    for key, values in provides.items():
        if not isinstance(values, list) or not all(isinstance(v, str) and SKILL_RE.match(v) for v in values):
            raise TagError(f"provides.{key} must be a list of names")
        out["provides"][key] = list(dict.fromkeys(values))
    return out


def load(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise TagError(f"{path} is not valid JSON: {error}")
    if not isinstance(data, dict) or not isinstance(data.get("tags", []), list):
        raise TagError(f"{path} must hold an object with a tags list")
    return [validate(tag) for tag in data.get("tags", [])]


def save(path: Path, tags: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tags-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump({"tags": tags}, handle, indent=2)
        handle.write("\n")
    os.replace(tmp, path)


def add(path: Path, tag: dict, merge: bool = False) -> dict:
    """Add a tag to the user file. An existing id is replaced unless merge is true, which unions its lists."""
    new = validate(tag)
    explicit = {key for key in ("name", "domain", "status") if tag.get(key)}
    tags = load(path)
    for i, old in enumerate(tags):
        if old["id"] == new["id"]:
            if merge:
                for key in ("name", "domain", "status"):
                    if key not in explicit:
                        new[key] = old[key]
                for field in LIST_FIELDS:
                    new[field] = list(dict.fromkeys(old[field] + new[field]))
                new["external"] = old["external"] + [e for e in new["external"] if e not in old["external"]]
                for key in set(old["provides"]) | set(new["provides"]):
                    new["provides"][key] = list(dict.fromkeys(old["provides"].get(key, []) + new["provides"].get(key, [])))
                new["provides"] = {k: v for k, v in new["provides"].items() if v}
            tags[i] = new
            break
    else:
        tags.append(new)
    save(path, tags)
    return new


def remove(path: Path, tag_id: str) -> bool:
    tags = load(path)
    kept = [t for t in tags if t["id"] != tag_id]
    if len(kept) == len(tags):
        return False
    save(path, kept)
    return True
