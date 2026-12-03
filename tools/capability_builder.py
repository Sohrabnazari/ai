#!/usr/bin/env python3
"""Scaffold a new skill, agent or bot for any job, and tag it so it installs like everything else.

    capability_builder.py new skill NAME --description "..."            [--out DIR] [--tag ID]
    capability_builder.py new agent NAME --description "..." [--tools "Read, Grep"] [--model haiku] [--out DIR] [--tag ID]
    capability_builder.py new bot   NAME --description "Makes ... end to end ..." --audience "creators who ..."
                                    [--stages "research,script,edit,QA,delivery"] [--for claude,cursor,grok,codex] [--out DIR] [--tag ID]
    capability_builder.py check PATH...        fail while any [fill in: ...] marker is left, or a file is malformed

The builder writes structure with clearly marked blanks. A person or an AI agent fills the blanks with real content;
`check` refuses unfinished scaffolds. Files are written only under --out, never overwritten without --force, and
no secrets or network access are involved. The only built-in limits: a bot that publishes, spends money or messages
people gets a human approval point, and generated files carry no credentials.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}$")
MARK_RE = re.compile(r"\[fill in[^\]]*\]")
PROVIDERS = ("claude", "cursor", "grok", "codex")
PROJECTION_NOTE = "Draft for {p}: the file location comes from the provider manifest; confirm the field names against that tool's own documentation."


class BuildError(ValueError):
    pass


def title(name: str) -> str:
    return " ".join(w.capitalize() for w in name.split("-"))


def one_line(text: str, limit: int = 600) -> str:
    text = " ".join((text or "").split())
    if not text:
        raise BuildError("a description is required")
    return text[:limit]


def validate_name(name: str) -> str:
    if not NAME_RE.match(name or ""):
        raise BuildError("name must be lowercase letters, digits and hyphens, 2 to 49 characters, starting with a letter or digit")
    return name


def write(path: Path, text: str, out: Path, force: bool) -> Path:
    resolved = path.resolve()
    if out.resolve() not in resolved.parents:
        raise BuildError(f"refusing to write outside {out}: {path}")
    if resolved.exists() and not force:
        raise BuildError(f"{path} already exists (use --force to replace it)")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_text(text, encoding="utf-8")
    return resolved


def skill_text(name: str, description: str) -> str:
    return f"""---
name: {name}
description: {description}
---

# {title(name)}

{description}

## When to use

- [fill in: the situations where this skill should be used]

## When not to use

- [fill in: look-alike situations it should leave alone]

## Collect first

- [fill in: the inputs, files or decisions needed before starting]

## Steps

1. [fill in: the first concrete step]
2. [fill in: the next step; name tools, commands or files, not goals]

## Output

[fill in: what the result looks like and where it is saved]

## Guardrails

- Never put secrets or personal data in the output.
- Ask a human before anything is published, sent, bought or deleted.
- [fill in: limits specific to this job]

## Done when

- [fill in: checks that prove the job is finished]
"""


def agent_text(name: str, description: str, tools: str, model: str) -> str:
    return f"""---
name: {name}
description: {description}
tools: {tools}
model: {model}
---

You are {title(name)}. {description}

## How you work

1. [fill in: the first thing you do with a new task]
2. [fill in: how you check your own work before reporting]

## Report

[fill in: what you hand back, in what order, and what you flag as uncertain]

## Limits

- Stay inside the task you were given; stop and report when you need more scope.
- Ask a human before anything is published, sent, bought or deleted.
"""


def bot_card(name: str, description: str, audience: str, stages: list[str]) -> str:
    stage_blocks = "".join(f"\n### {i}. {s.strip().capitalize()}\n\n[fill in: what this stage does, its input and the artifact it produces]\n"
                           for i, s in enumerate(stages, 1))
    card = f"{description.rstrip('.')}. For {audience.rstrip('.')}." if audience else description
    return f"""# {title(name)}

{card}

## What it does

[fill in: two or three sentences on the end-to-end result and what makes it good]

## Workflow
{stage_blocks}
## Tools it may use

- [fill in: the tools, files and services this bot is allowed to use]

## Approval points

A human approves before the bot publishes, posts, sends messages, spends money, deletes work or uses an account.
- [fill in: any further points where it must stop and ask]

## Guardrails

- No secrets, tokens or personal data in files or outputs.
- Sources and evidence are recorded for every claim it makes.
- [fill in: rules specific to this job, for example quality bars or content rules]

## Done when

- [fill in: the checks every delivery must pass]
"""


def projection(provider: str, name: str, description: str, body: str) -> tuple[str, str]:
    note = PROJECTION_NOTE.format(p=provider)
    if provider == "claude":
        return f".claude/agents/{name}.md", f"---\nname: {name}\ndescription: {description}\ntools: Read, Grep, Glob, Bash\nmodel: haiku\n---\n\n{body}"
    if provider == "cursor":
        return f".cursor/agents/{name}.md", f"---\nname: {name}\ndescription: {description}\n---\n\n<!-- {note} -->\n\n{body}"
    if provider == "grok":
        return f".grok/agents/{name}.md", f"---\nname: {name}\ndescription: {description}\n---\n\n<!-- {note} -->\n\n{body}"
    if provider == "codex":
        escaped = body.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
        return f".codex/agents/{name}.toml", f'# {note}\nname = "{name}"\ndescription = "{description.replace(chr(34), chr(39))}"\ndeveloper_instructions = """\n{escaped}"""\n'
    raise BuildError(f"unknown provider: {provider}")


def new(kind: str, name: str, description: str, out: Path, *, audience: str = "", stages: str = "", tools: str = "Read, Grep, Glob",
        model: str = "haiku", providers: list[str] | None = None, force: bool = False) -> list[Path]:
    validate_name(name)
    description = one_line(description)
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    if kind == "skill":
        written.append(write(out / "skills" / name / "SKILL.md", skill_text(name, description), out, force))
    elif kind == "agent":
        written.append(write(out / ".claude" / "agents" / f"{name}.md", agent_text(name, description, tools, model), out, force))
    elif kind == "bot":
        steps = [s for s in (stages or "research,plan,build,review,deliver").split(",") if s.strip()]
        body = bot_card(name, description, one_line(audience, 300) if audience else "", steps)
        written.append(write(out / "bots" / name / "bot.md", body, out, force))
        for provider in (providers or ["claude"]):
            rel, text = projection(provider, name, description, body)
            written.append(write(out / rel, text, out, force))
    else:
        raise BuildError(f"unknown kind: {kind}")
    return written


def check(paths: list[Path]) -> list[str]:
    problems = []
    for path in paths:
        files = [p for p in path.rglob("*") if p.is_file() and p.suffix in (".md", ".toml")] if path.is_dir() else [path]
        for file in files:
            text = file.read_text(encoding="utf-8")
            for marker in MARK_RE.findall(text):
                problems.append(f"{file}: unfinished {marker}")
            if file.name == "SKILL.md" and not re.match(r"^---\nname: [a-z0-9-]+\ndescription: .+\n---\n", text):
                problems.append(f"{file}: missing name or description frontmatter")
    return problems


def tag_it(tag_id: str, kind: str, name: str, tags_file: str | None, label: str | None) -> Path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "installer"))
    import tagstore
    path = tagstore.user_path(tags_file)
    provides = {"bot": {"bots": [name]}, "agent": {"agents": [name]}, "skill": {"skills": [name]}}[kind]
    tag = {"id": tag_id, "provides": provides}
    if label:
        tag["name"] = label
    if kind == "skill":
        tag["skills"] = [name]
    tagstore.add(path, tag, merge=True)
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    n = sub.add_parser("new")
    n.add_argument("kind", choices=("skill", "agent", "bot"))
    n.add_argument("name")
    n.add_argument("--description", required=True)
    n.add_argument("--audience", default="")
    n.add_argument("--stages", default="")
    n.add_argument("--tools", default="Read, Grep, Glob")
    n.add_argument("--model", default="haiku")
    n.add_argument("--for", dest="providers", default="claude", help="comma list from claude,cursor,grok,codex or 'all'")
    n.add_argument("--out", default=".")
    n.add_argument("--force", action="store_true")
    n.add_argument("--tag", help="add the result to this action tag in your user tags file")
    n.add_argument("--tag-name", help="display name when --tag creates a new tag")
    n.add_argument("--tags-file")
    c = sub.add_parser("check")
    c.add_argument("paths", nargs="+")
    a = ap.parse_args(argv)
    try:
        if a.command == "check":
            problems = check([Path(p) for p in a.paths])
            for p in problems:
                print("UNFINISHED: " + p)
            print("ok: no unfinished markers" if not problems else f"{len(problems)} problem(s)")
            return 1 if problems else 0
        providers = list(PROVIDERS) if a.providers == "all" else [p.strip() for p in a.providers.split(",") if p.strip()]
        bad = [p for p in providers if p not in PROVIDERS]
        if bad:
            raise BuildError("unknown provider: " + ", ".join(bad))
        written = new(a.kind, a.name, a.description, Path(a.out), audience=a.audience, stages=a.stages, tools=a.tools,
                      model=a.model, providers=providers, force=a.force)
        for w in written:
            print("wrote " + str(w))
        if a.tag:
            print("tag @" + a.tag + " saved in " + str(tag_it(a.tag, a.kind, a.name, a.tags_file, a.tag_name)))
        print("Next: replace every [fill in: ...] with real content, then run: capability_builder.py check " + str(Path(a.out)))
        return 0
    except (BuildError, ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
