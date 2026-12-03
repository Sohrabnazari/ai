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

SEGMENT = r"[a-z0-9][a-z0-9-]{0,39}"
# A flat id ("web-frontend") or a dotted namespaced id ("sohrab.creator.explainer-video", up to five segments).
ID_RE = re.compile(rf"^{SEGMENT}(?:\.{SEGMENT}){{0,4}}$")
MAX_ID = 100
SKILL_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
SOURCE_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")
LIST_FIELDS = ("packs", "skills", "gaps", "aliases", "approval_gates", "risk", "verification", "requires")
PROVIDES = ("bots", "agents", "skills", "workflows", "packs")
SCOPES = ("built-in", "org", "user", "project")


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
    if not isinstance(tag_id, str) or len(tag_id) > MAX_ID or not ID_RE.match(tag_id):
        raise TagError("tag id must be lowercase letters, digits and hyphens, optionally dot-separated like sohrab.creator.explainer-video")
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
    for name in out["requires"]:
        if not ID_RE.match(name):
            raise TagError(f"requires must list tag ids: {name}")
    out["aliases"] = [a[:80] for a in out["aliases"]]
    out["version"] = str(tag.get("version") or "1.0.0")[:20]
    if not re.match(r"^\d+\.\d+\.\d+$", out["version"]):
        raise TagError("version must look like 1.0.0")
    out["description"] = " ".join(str(tag.get("description") or "").split())[:600]
    prov = tag.get("provenance", {})
    if not isinstance(prov, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in prov.items()):
        raise TagError("provenance must be an object of text values")
    out["provenance"] = {k: v[:200] for k, v in prov.items()}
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
        if not isinstance(values, list) or not all(isinstance(v, str) and (SKILL_RE.match(v) or ID_RE.match(v)) for v in values):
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
    if path.is_file():
        backup = path.with_name(path.name + ".bak")
        backup.write_bytes(path.read_bytes())  # one level of undo: `tags restore`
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


def restore(path: Path) -> bool:
    """Put the previous version of the user file back (one level)."""
    backup = path.with_name(path.name + ".bak")
    if not backup.is_file():
        return False
    data = backup.read_bytes()
    current = path.read_bytes() if path.is_file() else None
    path.write_bytes(data)
    if current is not None:
        backup.write_bytes(current)  # restoring twice toggles back
    return True


def scope_paths(project: str | os.PathLike | None = None, user_file: str | os.PathLike | None = None) -> list[tuple[str, Path]]:
    """Registries in precedence order, lowest first: org, user, project. The built-in catalog is loaded separately."""
    paths = []
    org = os.environ.get("AI_KIT_ORG_TAGS_FILE")
    if org:
        paths.append(("org", Path(org).expanduser()))
    paths.append(("user", user_path(user_file)))
    if project:
        paths.append(("project", Path(project) / ".ai" / "action-tags.json"))
    return paths


def find(tags: list[dict], text: str) -> list[dict]:
    """Rank tags against plain words: id, name, aliases and description. No matches returns an empty list."""
    words = [w for w in re.split(r"[^a-z0-9]+", text.lower()) if len(w) > 2]
    scored = []
    for tag in tags:
        fields = [(tag["id"].lower(), 3), (tag["name"].lower(), 3), (" ".join(tag.get("aliases", [])).lower(), 3), (tag.get("description", "").lower(), 1)]
        score = sum(weight for word in words for field, weight in fields if word in field)
        if score:
            scored.append((score, tag))
    return [t for _, t in sorted(scored, key=lambda x: (-x[0], x[1]["id"]))]
