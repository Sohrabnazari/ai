#!/usr/bin/env python3
"""Dependency-aware pack installer and safe provider-native project attachment."""
from __future__ import annotations
import argparse, hashlib, json, os, re, shutil, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tagstore  # noqa: E402

ROOT = Path(os.environ.get("AI_TEMPLATE_ROOT", Path(__file__).resolve().parents[1])).resolve()
LOCK = Path(".ai/lock.json")
BACKUPS = Path(".ai/backups")
SUPPORTED_PROJECTIONS = {"claude"}

class Error(Exception):
    pass

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def rel(value: str) -> Path:
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise Error("Unsafe relative path: " + str(value))
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in value.split("/")):
        raise Error("Unsafe relative path: " + value)
    return Path(*path.parts)

def read(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise Error(f"Cannot read {path}: {exc}") from exc

def catalog():
    registry = read(ROOT / "registry/packs.json")
    result = {}
    for pack_id, relative in registry.items():
        folder = (ROOT / relative).resolve()
        if folder.parent != ROOT / "packs":
            raise Error("Pack path escapes packs/: " + relative)
        manifest = read(folder / "manifest.json")
        if manifest.get("id") != pack_id:
            raise Error("Manifest ID mismatch: " + pack_id)
        result[pack_id] = (folder, manifest)
    return result

TAGS_FILE = None  # set from --tags-file; otherwise AI_KIT_TAGS_FILE or the default user file
PROJECT_DIR = None  # the install target, so its own .ai/action-tags.json joins the registries

def action_tags(project=None):
    """Registries in precedence order, lowest first: built-in, org, user, project. A later one overrides an earlier one
    with the same id and says so; nothing is replaced silently."""
    catalog_file = read(ROOT / "registry/action-tags.json")
    tags = {tag["id"]: dict(tag, source="built-in", external=[], provides={}, aliases=[], requires=[], approval_gates=[],
                            risk=[], verification=[], version="1.0.0", description="", provenance={})
            for tag in catalog_file["tags"]}
    for scope, path in tagstore.scope_paths(project or PROJECT_DIR, TAGS_FILE):
        try:
            mine = tagstore.load(path)
        except tagstore.TagError as error:
            raise Error(scope + " tags file: " + str(error))
        for tag in mine:
            if tag["id"] in tags:
                print("Note: the " + scope + " tag @" + tag["id"] + " overrides the " + tags[tag["id"]]["source"] + " one.")
            tags[tag["id"]] = dict(tag, source=scope)
    return tags

def expand_tags(requested, _seen=None):
    """Replace @tag entries with the packs of that action tag, keeping order and removing duplicates.
    A tag may require other tags; they are expanded first and a cycle is an error."""
    tags = None
    external_commands = []
    packs, recommended_skills = [], []
    for item in requested:
        if not item.startswith("@"):
            expanded = [item]
        else:
            tags = tags or action_tags()
            tag = tags.get(item[1:])
            if tag is None:
                raise Error("Unknown action tag: " + item + " (run: manage.py tags)")
            if not (tag["packs"] or tag["skills"] or tag.get("external")):
                raise Error("Action tag has nothing to install yet: " + item)
            missing = [p for p in tag["packs"] if p not in catalog()]
            if missing:
                raise Error("Action tag @" + tag["id"] + " lists packs this kit does not have: " + ", ".join(missing)
                            + " (build them with tools/capability_builder.py, or remove them from the tag)")
            expanded = list(tag["packs"])
            seen = (_seen or []) + [tag["id"]]
            for needed in tag.get("requires", []):
                if needed in seen:
                    raise Error("Action tags require each other in a cycle: " + " -> ".join(seen + [needed]))
                sub_packs, sub_skills, sub_external = expand_tags(["@" + needed], seen)
                expanded = sub_packs + expanded
                recommended_skills.extend(sub_skills)
                external_commands.extend(sub_external)
            recommended_skills.extend(tag["skills"])
            if tag.get("approval_gates"):
                print("Note: @" + tag["id"] + " needs a human to approve: " + ", ".join(tag["approval_gates"]) + ".")
            for ext in tag.get("external", []):
                external_commands.append("npx skills add " + ext["source"] + " --skill " + ext["skill"] + " -y -a claude-code")
            provided = tag.get("provides") or {}
            if provided:
                print("Note: @" + tag["id"] + " also provides " + "; ".join(k + ": " + ", ".join(v) for k, v in provided.items()) + " (live in your project, not installed from this kit).")
            if tag["gaps"]:
                print("Note: @" + tag["id"] + " is " + tag["status"] + "; not covered yet: " + "; ".join(tag["gaps"]))
        for pack in expanded:
            if pack not in packs:
                packs.append(pack)
    return packs, list(dict.fromkeys(recommended_skills)), list(dict.fromkeys(external_commands))

def resolve(requested, packs):
    order, visiting, visited = [], set(), set()
    def visit(pack_id):
        if pack_id not in packs:
            raise Error("Unknown pack: " + pack_id)
        if pack_id in visiting:
            raise Error("Dependency cycle at " + pack_id)
        if pack_id in visited:
            return
        visiting.add(pack_id)
        for dependency in packs[pack_id][1].get("dependencies", {}).get("packs", []):
            visit(dependency)
        visiting.remove(pack_id)
        visited.add(pack_id)
        order.append(pack_id)
    for item in requested:
        visit(item)
    return order

def load_lock(target):
    path = target / LOCK
    if not path.exists():
        return {"schemaVersion": 1, "repository": "Sohrabnazari/ai", "packs": {}, "files": {}}
    data = read(path)
    if data.get("schemaVersion") != 1 or not isinstance(data.get("files"), dict):
        raise Error("Unsupported lockfile")
    return data

def assert_no_symlink(target: Path, path: Path):
    try:
        parts = path.relative_to(target).parts
    except ValueError as exc:
        raise Error("Managed path is outside target: " + str(path)) from exc
    current = target
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise Error("Refusing symlink in managed path: " + str(current))

def source_file(folder: Path, relative: str) -> Path:
    source = (folder / rel(relative)).resolve()
    if folder.resolve() not in source.parents or not source.is_file():
        raise Error("Invalid source " + relative)
    return source

def merge_hook_fragments(base: dict, fragments: list[dict]) -> bytes:
    result = json.loads(json.dumps(base))
    if not isinstance(result, dict):
        raise Error("Existing Claude settings must be a JSON object")
    hooks = result.get("hooks", {})
    if not isinstance(hooks, dict):
        raise Error("Cannot safely merge hooks: existing hooks value is not an object")
    hooks = json.loads(json.dumps(hooks))
    for fragment in fragments:
        if not isinstance(fragment, dict) or set(fragment) != {"hooks"} or not isinstance(fragment["hooks"], dict):
            raise Error("Only the allowlisted hooks settings key can be projected")
        for event, incoming in fragment["hooks"].items():
            if not isinstance(event, str) or not isinstance(incoming, list):
                raise Error("Invalid Claude hook projection")
            existing = hooks.get(event, [])
            if not isinstance(existing, list):
                raise Error("Cannot safely merge hook event: " + event)
            for entry in incoming:
                if entry not in existing:
                    existing.append(entry)
            hooks[event] = existing
    if hooks:
        result["hooks"] = hooks
    return (json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf-8")

def validate_hook_fragment(fragment: dict):
    if not isinstance(fragment, dict) or set(fragment) != {"hooks"} or not isinstance(fragment["hooks"], dict):
        raise Error("Only the allowlisted hooks settings key can be projected")
    for event, groups in fragment["hooks"].items():
        if event != "Stop" or not isinstance(groups, list):
            raise Error("Only the Stop reminder hook can be projected")
        for group in groups:
            if not isinstance(group, dict) or set(group) != {"hooks"} or not isinstance(group["hooks"], list):
                raise Error("Invalid Stop hook group")
            for hook in group["hooks"]:
                command = hook.get("command") if isinstance(hook, dict) else None
                if (not isinstance(hook, dict) or set(hook) != {"type", "command"}
                        or hook.get("type") != "command"
                        or not isinstance(command, str)
                        or not re.fullmatch(r"echo '[A-Za-z0-9 .,/:_-]+'", command)):
                    raise Error("Only a single-quoted, static echo reminder may be projected")


def decide(path: str, strategy: str, content: bytes, previous: dict, target: Path):
    destination = target / rel(path)
    assert_no_symlink(target, destination)
    current_hash = sha(destination.read_bytes()) if destination.is_file() else None
    desired_hash = sha(content)
    ownership = previous.get(path)
    if current_hash is None:
        action = "create"
    elif strategy in ("create-if-missing", "json-merge-if-unmodified") and not ownership:
        action = "skip-existing"
    elif ownership and ownership.get("installedHash") == current_hash:
        action = "unchanged" if current_hash == desired_hash else "update"
    else:
        action = "conflict"
    return action, desired_hash

def plan(target: Path, requested: list[str], provider: str | None = None):
    packs = catalog()
    resolved = resolve(requested, packs)
    entries, settings_fragments, skill_ids = {}, {}, []
    for pack_id in resolved:
        folder, manifest = packs[pack_id]
        for skill in manifest.get("dependencies", {}).get("skills", []):
            if skill not in skill_ids:
                skill_ids.append(skill)
        for item in manifest.get("files", []):
            source = source_file(folder, item["source"])
            destination = rel(item["destination"])
            if destination.parts[:2] != (".ai", "vendor"):
                raise Error("Pack destinations must stay under .ai/vendor")
            strategy = item["strategy"]
            if strategy not in ("create-if-missing", "replace-if-unmodified"):
                raise Error("Unsupported pack file strategy")
            key = destination.as_posix()
            if key in entries:
                raise Error("Duplicate destination: " + key)
            entries[key] = {
                "path": key, "pack": pack_id, "version": manifest["version"],
                "source": source, "content": source.read_bytes(), "strategy": strategy, "kind": "pack",
            }
        if provider:
            if provider not in SUPPORTED_PROJECTIONS:
                raise Error("Unsupported native projection provider: " + provider)
            for projection in manifest.get("projections", []):
                if projection.get("provider") != provider:
                    continue
                source = source_file(folder, projection["source"])
                destination = rel(projection["destination"])
                key = destination.as_posix()
                kind = projection["kind"]
                if kind == "agent":
                    if not key.startswith(".claude/agents/") or projection["strategy"] != "create-if-missing":
                        raise Error("Claude agent projections must use create-if-missing under .claude/agents/")
                    if key in entries:
                        raise Error("Duplicate destination: " + key)
                    entries[key] = {
                        "path": key, "pack": pack_id, "version": manifest["version"], "source": source,
                        "content": source.read_bytes(), "strategy": "create-if-missing", "kind": "projection",
                        "provider": provider,
                    }
                elif kind == "settings":
                    if key != ".claude/settings.json" or projection["strategy"] != "json-merge-if-unmodified":
                        raise Error("Claude settings projections must target .claude/settings.json with json-merge-if-unmodified")
                    if projection.get("includeKeys") != ["hooks"]:
                        raise Error("Claude settings projections may include only the hooks key")
                    source_data = read(source)
                    if not isinstance(source_data, dict) or not isinstance(source_data.get("hooks"), dict):
                        raise Error("Claude settings source must contain an object-valued hooks key")
                    fragment = {"hooks": source_data["hooks"]}
                    validate_hook_fragment(fragment)
                    settings_fragments.setdefault(key, []).append((pack_id, manifest["version"], fragment))
                else:
                    raise Error("Unsupported projection kind: " + str(kind))

    assert_no_symlink(target, target / LOCK)
    lock = load_lock(target)
    operations, conflicts, notes = [], [], []
    for key, entry in sorted(entries.items()):
        action, desired_hash = decide(key, entry["strategy"], entry["content"], lock["files"], target)
        operation = dict(entry)
        operation.update({"contentHash": desired_hash, "action": action})
        operations.append(operation)
        if action == "conflict":
            conflicts.append(key)
        elif action == "skip-existing":
            notes.append("Preserved existing unowned project file: " + key)

    for key, fragments in sorted(settings_fragments.items()):
        destination = target / rel(key)
        assert_no_symlink(target, destination)
        current_hash = sha(destination.read_bytes()) if destination.is_file() else None
        ownership = lock["files"].get(key)
        if current_hash is not None and not ownership:
            operations.append({
                "path": key, "pack": fragments[-1][0], "version": fragments[-1][1], "content": b"",
                "contentHash": current_hash, "strategy": "json-merge-if-unmodified",
                "kind": "projection", "provider": provider, "action": "skip-existing",
            })
            notes.append("Preserved existing unowned Claude settings; review the hooks fragment manually: " + key)
            continue
        if current_hash is not None and ownership.get("installedHash") != current_hash:
            operations.append({
                "path": key, "pack": fragments[-1][0], "version": fragments[-1][1], "content": b"",
                "contentHash": current_hash, "strategy": "json-merge-if-unmodified",
                "kind": "projection", "provider": provider, "action": "conflict",
            })
            conflicts.append(key)
            continue
        base = read(destination) if current_hash is not None else {}
        content = merge_hook_fragments(base, [fragment for _, _, fragment in fragments])
        desired_hash = sha(content)
        action = "create" if current_hash is None else ("unchanged" if current_hash == desired_hash else "update")
        operations.append({
            "path": key, "pack": fragments[-1][0], "version": fragments[-1][1], "content": content,
            "contentHash": desired_hash, "strategy": "json-merge-if-unmodified",
            "kind": "projection", "provider": provider, "action": action,
        })

    skill_commands = [
        ["npx", "skills", "add", "Sohrabnazari/ai", "--skill", skill, "-y", "-a", "claude-code"]
        for skill in skill_ids
    ] if provider == "claude" else []
    return resolved, operations, conflicts, lock, skill_commands, notes

def show(resolved, operations, conflicts, skill_commands=None, notes=None):
    print("Resolved packs: " + " -> ".join(resolved))
    for operation in operations:
        print(f"{operation['action']:12} {operation['path']} [{operation['pack']}]")
    for note in notes or []:
        print("NOTE: " + note)
    if skill_commands:
        print("Skills are separate from pack installation. Review and run these commands manually:")
        for command in skill_commands:
            print("  " + " ".join(command))
    if conflicts:
        print("Conflicts:")
        for path in conflicts:
            print("  " + path)
        print("No changes will be made; resolve conflicts first.")

def lock_bytes(data):
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")

def atomic_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".ai-tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def apply(target, resolved, operations, conflicts, old_lock):
    if conflicts:
        raise Error("Install aborted due to conflicts")
    changes = [item for item in operations if item["action"] in ("create", "update")]
    if not changes:
        print("Nothing to apply")
        return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = target / BACKUPS / stamp
    assert_no_symlink(target, backup)
    records = []
    new_lock = json.loads(json.dumps(old_lock))
    new_lock["updatedAt"] = stamp
    pack_catalog = catalog()
    for pack_id in resolved:
        new_lock["packs"][pack_id] = {"version": pack_catalog[pack_id][1]["version"]}
    for operation in changes:
        record = {
            "pack": operation["pack"], "version": operation["version"],
            "strategy": operation["strategy"], "installedHash": operation["contentHash"],
        }
        if operation.get("provider"):
            record["provider"] = operation["provider"]
            record["kind"] = operation["kind"]
        new_lock["files"][operation["path"]] = record

    lock_path = target / LOCK
    assert_no_symlink(target, lock_path)
    previous_lock_hash = sha(lock_path.read_bytes()) if lock_path.is_file() else None
    installed_lock_hash = sha(lock_bytes(new_lock))
    staged = []
    try:
        for operation in changes:
            destination = target / rel(operation["path"])
            assert_no_symlink(target, destination)
            existed = destination.is_file()
            record = {"path": operation["path"], "existed": existed, "installedHash": operation["contentHash"]}
            if existed:
                backup_file = backup / rel(operation["path"])
                backup_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, backup_file)
                record["backupHash"] = sha(backup_file.read_bytes())
            records.append(record)
            destination.parent.mkdir(parents=True, exist_ok=True)
            fd, temporary = tempfile.mkstemp(prefix=".ai-install-", dir=destination.parent)
            with os.fdopen(fd, "wb") as stream:
                stream.write(operation["content"])
                stream.flush()
                os.fsync(stream.fileno())
            staged.append((Path(temporary), destination))

        backup.mkdir(parents=True, exist_ok=True)
        metadata = {
            "createdAt": stamp, "files": records, "previousLock": old_lock,
            "previousLockHash": previous_lock_hash, "installedLockHash": installed_lock_hash,
        }
        (backup / "backup.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        for temporary, destination in staged:
            os.replace(temporary, destination)
        atomic_json(lock_path, new_lock)
        print(f"Applied {len(changes)} file changes. Backup: {backup}")
    except Exception:
        for temporary, _ in staged:
            temporary.unlink(missing_ok=True)
        for record in reversed(records):
            destination = target / rel(record["path"])
            backup_file = backup / rel(record["path"])
            if record["existed"] and backup_file.is_file():
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backup_file, destination)
            elif not record["existed"]:
                destination.unlink(missing_ok=True)
        if previous_lock_hash is None:
            lock_path.unlink(missing_ok=True)
        else:
            atomic_json(lock_path, old_lock)
        raise

def rollback(target):
    assert_no_symlink(target, target / BACKUPS)
    backup_dirs = sorted(
        item for item in (target / BACKUPS).iterdir()
        if item.is_dir() and (item / "backup.json").is_file()
    ) if (target / BACKUPS).exists() else []
    if not backup_dirs:
        raise Error("No backup available")
    folder = backup_dirs[-1]
    assert_no_symlink(target, folder / "backup.json")
    data = read(folder / "backup.json")
    lock_path = target / LOCK
    assert_no_symlink(target, lock_path)
    current_lock_hash = sha(lock_path.read_bytes()) if lock_path.is_file() else None
    if current_lock_hash != data.get("installedLockHash"):
        raise Error("Rollback conflict: project lockfile changed after this installation")
    for record in data["files"]:
        destination = target / rel(record["path"])
        backup_file = folder / rel(record["path"])
        assert_no_symlink(target, destination)
        assert_no_symlink(target, backup_file)
        current_hash = sha(destination.read_bytes()) if destination.is_file() else None
        if current_hash != record["installedHash"]:
            raise Error("Rollback conflict: managed file changed after installation: " + record["path"])
        if record["existed"] and (not backup_file.is_file() or sha(backup_file.read_bytes()) != record.get("backupHash")):
            raise Error("Incomplete or modified backup: " + str(backup_file))
    for record in reversed(data["files"]):
        destination = target / rel(record["path"])
        backup_file = folder / rel(record["path"])
        if record["existed"]:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup_file, destination)
        else:
            destination.unlink(missing_ok=True)
    if data.get("previousLockHash") is None:
        lock_path.unlink(missing_ok=True)
    else:
        atomic_json(lock_path, data["previousLock"])
    print("Rolled back " + str(folder))

def handle_tags(args):
    project = args.project.resolve() if args.project else None
    if args.scope == "project":
        if not project:
            raise Error("--scope project needs --project DIR")
        path = project / ".ai" / "action-tags.json"
    else:
        path = tagstore.user_path(TAGS_FILE)
    words = args.tag_id
    try:
        if args.action == "list":
            for tag in action_tags(project).values():
                extra = ", ".join(tag["packs"] + [e["skill"] for e in tag.get("external", [])])
                print(tag["id"].ljust(36) + tag["status"].ljust(11) + tag["source"].ljust(10) + extra)
            print("Your tags file: " + str(path))
            return
        if args.action == "find":
            if not words:
                raise Error("tags find needs words, for example: tags find explainer video bot")
            hits = tagstore.find(list(action_tags(project).values()), " ".join(words))
            if not hits:
                print("No tag matches. Create one: tags add <id> ... or tools/capability_builder.py new bot ...")
            for tag in hits[:8]:
                print(tag["id"].ljust(36) + tag["source"].ljust(10) + (tag.get("description") or tag["name"])[:80])
            return
        if args.action == "restore":
            if not tagstore.restore(path):
                raise Error("There is no earlier version of " + str(path))
            print("Restored the previous version of " + str(path) + " (run again to undo the restore)")
            return
        if len(words) != 1:
            raise Error("tags " + args.action + " needs exactly one tag id")
        tag_id = words[0]
        if args.action == "show":
            tag = action_tags(project).get(tag_id)
            if tag is None:
                raise Error("Unknown action tag: " + tag_id)
            print(json.dumps(tag, indent=2))
            return
        if args.action == "add":
            external = []
            for item in args.external:
                source, _, skill = item.partition(":")
                external.append({"source": source, "skill": skill})
            tag = tagstore.add(path, {"id": tag_id, "name": args.name, "domain": args.domain, "status": args.status,
                                      "description": args.description, "version": args.version, "aliases": args.alias,
                                      "requires": args.requires, "approval_gates": args.gate, "risk": args.risk,
                                      "verification": args.verify, "packs": args.pack, "skills": args.skill,
                                      "external": external, "gaps": args.gap,
                                      "provenance": {"created_with": "installer/manage.py tags add"}},
                               merge=args.merge)
            missing = [p for p in tag["packs"] if p not in catalog()]
            print("Saved @" + tag["id"] + " in " + str(path))
            if missing:
                print("Note: these packs are not in this kit yet and will block install until they exist: " + ", ".join(missing))
            return
        if args.action == "remove":
            if not tagstore.remove(path, tag_id):
                raise Error("No such tag in that file (built-in tags cannot be removed): " + tag_id)
            print("Removed @" + tag_id + " from " + str(path))
    except tagstore.TagError as error:
        raise Error(str(error))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "install", "attach"):
        command = sub.add_parser(name)
        command.add_argument("target", type=Path)
        command.add_argument("packs", nargs="+")
        command.add_argument("--provider", choices=("claude",), required=(name == "attach"))
        command.add_argument("--apply", action="store_true")
    tags_cmd = sub.add_parser("tags", help="list, show, add or remove action tags (your own tags live in a user file)")
    tags_cmd.add_argument("action", nargs="?", choices=("list", "show", "add", "remove", "find", "restore"), default="list")
    tags_cmd.add_argument("tag_id", nargs="*", help="a tag id (show, add, remove) or words to look for (find)")
    tags_cmd.add_argument("--description")
    tags_cmd.add_argument("--version")
    tags_cmd.add_argument("--alias", action="append", default=[], help="plain-language name that resolves to this tag (repeatable)")
    tags_cmd.add_argument("--requires", action="append", default=[], help="another tag this one expands first (repeatable)")
    tags_cmd.add_argument("--gate", action="append", default=[], help="something a human must approve (repeatable)")
    tags_cmd.add_argument("--risk", action="append", default=[])
    tags_cmd.add_argument("--verify", action="append", default=[], help="a check that proves the result (repeatable)")
    tags_cmd.add_argument("--scope", choices=("user", "project"), default="user", help="which of your files to write")
    tags_cmd.add_argument("--project", type=Path, help="the project folder, for --scope project and for listing its tags")
    tags_cmd.add_argument("--name")
    tags_cmd.add_argument("--domain")
    tags_cmd.add_argument("--status")
    tags_cmd.add_argument("--pack", action="append", default=[], help="a pack from this kit (repeatable)")
    tags_cmd.add_argument("--skill", action="append", default=[], help="a recommended skill name (repeatable)")
    tags_cmd.add_argument("--external", action="append", default=[], help="owner/repo:skill, printed as an install command, never run")
    tags_cmd.add_argument("--gap", action="append", default=[], help="something this tag does not cover yet (repeatable)")
    tags_cmd.add_argument("--merge", action="store_true", help="add to an existing user tag instead of replacing it")
    parser.add_argument("--tags-file", help="user tags file (default: AI_KIT_TAGS_FILE or ~/.config/ai-kit/action-tags.json)")
    status = sub.add_parser("status")
    status.add_argument("target", type=Path)
    rollback_command = sub.add_parser("rollback")
    rollback_command.add_argument("target", type=Path)
    args = parser.parse_args()
    global TAGS_FILE, PROJECT_DIR
    TAGS_FILE = args.tags_file
    if args.command in ("plan", "install", "attach"):
        PROJECT_DIR = args.target.resolve()
    if args.command == "tags":
        handle_tags(args)
        return
    target = args.target.resolve()
    if not target.is_dir() or target == ROOT:
        raise Error("Target must be an existing directory, not the template repository")
    if args.command in ("plan", "install", "attach"):
        args.packs, recommended, external = expand_tags(args.packs)
        resolved, operations, conflicts, old_lock, skill_commands, notes = plan(
            target, args.packs, getattr(args, "provider", None)
        )
        show(resolved, operations, conflicts, skill_commands, notes)
        if recommended:
            print("Recommended skills for the selected tags: " + ", ".join(recommended))
        if external:
            print("Install separately (printed, not run; review the source first):")
            for command in external:
                print("  " + command)
        if args.command == "plan":
            return
        if not args.apply:
            print("Dry run only. Add --apply to write files.")
            return
        apply(target, resolved, operations, conflicts, old_lock)
    elif args.command == "status":
        print(json.dumps(load_lock(target), indent=2))
    else:
        rollback(target)

if __name__ == "__main__":
    try:
        main()
    except Error as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        sys.exit(2)
