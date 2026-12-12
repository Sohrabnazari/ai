#!/usr/bin/env python3
"""Scaffold a new skill, agent or bot for any job, and tag it so it installs like everything else.

    capability_builder.py new skill NAME --description "..."            [--out DIR] [--tag ID]
    capability_builder.py new agent NAME --description "..." [--tools "Read, Grep"] [--model haiku] [--out DIR] [--tag ID]
    capability_builder.py new bot   NAME --description "Makes ... end to end ..." --audience "creators who ..."
                                    [--stages "research,script,edit,QA,delivery"] [--for claude,cursor,grok,codex] [--out DIR] [--tag ID]
    capability_builder.py check PATH...        fail while any [fill in: ...] marker is left, or a file is malformed
    capability_builder.py export bots/NAME --for chatgpt,gemini,grok,claude,cursor,codex [--out DIR] [--allow-drafts]
                                    regenerate provider files from the one canonical bot (bot.json + bot.md)
    capability_builder.py eval bots/NAME       structural evaluation: sections, approval rule, golden cases, license, no secrets
    capability_builder.py extend bots/NAME --stage "subtitles" [--after edit]     add a stage to an existing bot

The builder writes structure with clearly marked blanks. A person or an AI agent fills the blanks with real content;
`check` refuses unfinished scaffolds. Files are written only under --out, never overwritten without --force, and
no secrets or network access are involved. The only built-in limits: a bot that publishes, spends money or messages
people gets a human approval point, and generated files carry no credentials.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}$")
MARK_RE = re.compile(r"\[fill in[^\]]*\]")
PROVIDERS = ("claude", "cursor", "grok", "codex", "chatgpt", "gemini")
SECRET_RE = re.compile(r"((api[_-]?key|password|passwd|secret|token)\s*[:=]\s*[\"']?[A-Za-z0-9/+_.-]{8,}|bearer\s+[A-Za-z0-9._-]{16,}|sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)", re.I)
BOT_SECTIONS = ("Only job", "Anti-jobs", "Wakes when", "Stays quiet when", "Voice and style", "Reference files", "Workflow",
                "Output rules", "Tools it may use", "Approval points", "Guardrails", "Example requests", "Conversation starters", "Done when")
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


def yaml_scalar(text: str) -> str:
    """Quote a one-line value when plain YAML would misread it (for example 'a: b')."""
    if ": " in text or " #" in text or text[:1] in "[]{}&*!|>'\"%@`#,?:-":
        return json.dumps(text, ensure_ascii=False)
    return text


def skill_text(name: str, description: str) -> str:
    return f"""---
name: {name}
description: {yaml_scalar(description)}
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


def upper_first(text: str) -> str:
    text = text.strip()
    return text[:1].upper() + text[1:]


def stage_block(index: int, stage: str) -> str:
    return f"\n### {index}. {upper_first(stage)}\n\n[fill in: what this stage does, its input and the artifact it produces]\n"


def bot_card(name: str, description: str, audience: str, stages: list[str]) -> str:
    stage_blocks = "".join(stage_block(i, s) for i, s in enumerate(stages, 1))
    card = f"{description.rstrip('.')}. For {audience.rstrip('.')}." if audience else description
    return f"""# {title(name)}

{card}

## Only job

[fill in: the one outcome this bot owns, in one sentence]

## Anti-jobs

Things this bot must not do, even if asked:
- [fill in: work that belongs to another bot, person or tool]
- [fill in: actions that are out of bounds]

## Wakes when

- [fill in: the requests or events that start it]

## Stays quiet when

- [fill in: situations where it must say nothing and do nothing]

## Voice and style

[fill in: tone, language, formatting and brand rules]

## Reference files

- [fill in: the shared files it reads first, for example about.md, voice.md, brand kit; names and locations only, never secrets]

## Workflow
{stage_blocks}
## Output rules

- [fill in: what it shows before finishing, for example the draft first, then stop for approval]

## Tools it may use

- [fill in: the tools, files and services this bot is allowed to use, and the folders it may write to]

## Approval points

Silence is not approval: it waits for an explicit yes.
A human approves before the bot publishes, posts, schedules, sends messages, spends money, deletes work or uses an account.
- [fill in: any further points where it must stop and ask]

## Guardrails

- No secrets, tokens or personal data in files or outputs.
- Sources and evidence are recorded for every claim it makes.
- Scheduled or routine runs stay off unless the owner asks for them.
- [fill in: rules specific to this job, for example quality bars or content rules]

## Example requests

- [fill in: a real request someone would send]
- [fill in: a second, different request]

## Conversation starters

- [fill in: a short opening line a user could click or paste]

## Done when

- [fill in: the checks every delivery must pass]
"""


def bot_json(name: str, description: str, audience: str, stages: list[str], providers: list[str], action: str, uses: list[str]) -> str:
    import json
    return json.dumps({
        "id": name, "version": "0.1.0", "title": title(name), "description": description, "audience": audience,
        "actions": [action] if action else [], "stages": [s.strip() for s in stages], "providers": providers, "uses": uses,
        "license": "[fill in: license]", "author": "[fill in: author]",
        "required_secrets": [], "provenance": {"generator": "tools/capability_builder.py", "kind": "bot"},
        "note": "required_secrets lists secret NAMES only, never values. Creating this definition does not publish it anywhere.",
    }, indent=2, ensure_ascii=False) + "\n"


def runbook_text(name: str, action: str) -> str:
    install = f"python3 installer/manage.py install <project> @{action} --apply" if action else "[fill in: how to install, for example by action tag]"
    return f"""# Runbook: {title(name)}

For a person or an AI agent that needs to install, run, test and deploy this bot. The canonical definition is `bot.json` and `bot.md`; everything else is generated from them.

## Install

```bash
{install}
```

Then read `bot.md` and the files listed under Reference files.

## Run

- [fill in: how to start the bot in this project, with an example request and the expected first reply]

## Test

1. Run `python3 tools/capability_builder.py check bots/{name}` (no unfinished markers).
2. Run `python3 tools/capability_builder.py eval bots/{name}` (structure, approval rule, golden cases).
3. Send each prompt in `tests/cases.json` and compare with its `must` and `must_not` lists. Record the results in `tests/results.md`.

## Deploy to a provider

Creating a provider file does not publish anything. A person publishes it, using the steps for that provider.

| Provider | File | Steps |
|---|---|---|
| ChatGPT custom GPT | `exports/chatgpt/{name}.md` | [fill in: confirm the steps in the GPT builder, paste the instructions, add starters and knowledge files] |
| Gemini Gem | `exports/gemini/{name}.md` | [fill in: confirm the steps in Gemini, paste the instructions] |
| Grok bot | `.grok/agents/{name}.md` | [fill in: confirm how Grok loads agent files] |
| Claude agent | `.claude/agents/{name}.md` | Commit the file to the project; Claude Code loads it |
| Cursor | `.cursor/agents/{name}.md` | Commit the file to the project |
| Codex | `.codex/agents/{name}.toml` | [fill in: confirm the format against Codex documentation] |

## Approvals

The bot never publishes, spends, sends or uses an account without an explicit human yes. If a provider cannot enforce that, run it in drafts-only mode.

## Roll back

Delete the provider file and re-run `export` from the canonical definition; keep earlier versions in version control.
"""


def cases_text(name: str) -> str:
    import json
    case = lambda i: {"id": f"case-{i}", "prompt": "[fill in: a real request]", "must": ["[fill in: what a good answer includes]"],
                      "must_not": ["[fill in: what it must never do]"]}
    return json.dumps({"bot": name, "cases": [case(1), case(2), case(3)]}, indent=2) + "\n"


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
    if provider in ("chatgpt", "gemini"):
        target = "custom GPT" if provider == "chatgpt" else "Gem"
        builder = "the GPT builder" if provider == "chatgpt" else "the Gem editor"
        return (f"exports/{provider}/{name}.md",
                f"# {title(name)}: {target} definition\n\n> Creating this file does not publish a {target}. A person creates it in {builder}\n"
                f"> and pastes the sections below. {note}\n\n## Name\n\n{title(name)}\n\n## Description\n\n{description}\n\n"
                f"## Instructions (paste into {builder})\n\n{body}\n## Conversation starters\n\nTake them from the section above.\n\n"
                f"## Knowledge files\n\nUpload the files listed under Reference files. Never upload secrets or personal data.\n")
    raise BuildError(f"unknown provider: {provider}")


def new(kind: str, name: str, description: str, out: Path, *, audience: str = "", stages: str = "", tools: str = "Read, Grep, Glob",
        model: str = "haiku", providers: list[str] | None = None, force: bool = False, action: str = "", uses: list[str] | None = None) -> list[Path]:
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
        chosen = providers or ["claude"]
        written.append(write(out / "bots" / name / "bot.md", body, out, force))
        written.append(write(out / "bots" / name / "bot.json",
                             bot_json(name, description, audience, steps, chosen, action, uses or []), out, force))
        written.append(write(out / "bots" / name / "RUNBOOK.md", runbook_text(name, action), out, force))
        written.append(write(out / "bots" / name / "tests" / "cases.json", cases_text(name), out, force))
        for provider in chosen:
            rel, text = projection(provider, name, description, body)
            written.append(write(out / rel, text, out, force))
    else:
        raise BuildError(f"unknown kind: {kind}")
    return written


def check(paths: list[Path]) -> list[str]:
    problems = []
    for path in paths:
        files = [p for p in path.rglob("*") if p.is_file() and p.suffix in (".md", ".toml", ".json")] if path.is_dir() else [path]
        for file in files:
            text = file.read_text(encoding="utf-8")
            for marker in MARK_RE.findall(text):
                problems.append(f"{file}: unfinished {marker}")
            if file.name == "SKILL.md" and not re.match(r"^---\nname: [a-z0-9-]+\ndescription: .+\n---\n", text):
                problems.append(f"{file}: missing name or description frontmatter")
    return problems


def read_bot(bot_dir: Path) -> tuple[dict, str]:
    import json
    meta_path, card_path = bot_dir / "bot.json", bot_dir / "bot.md"
    if not meta_path.is_file() or not card_path.is_file():
        raise BuildError(f"{bot_dir} is not a bot folder (needs bot.json and bot.md)")
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise BuildError(f"{meta_path} is not valid JSON: {error}")
    return meta, card_path.read_text(encoding="utf-8")


def export(bot_dir: Path, providers: list[str], out: Path, *, force: bool = True, allow_drafts: bool = False) -> tuple[list[Path], list[str]]:
    """Regenerate provider files from the canonical bot. Returns the files written and honest notes about each target."""
    meta, body = read_bot(bot_dir)
    unfinished = check([bot_dir])
    if unfinished and not allow_drafts:
        raise BuildError("the bot still has unfinished markers (fix them, or pass --allow-drafts):\n  " + "\n  ".join(unfinished[:5]))
    name = validate_name(meta.get("id", ""))
    written, notes = [], []
    for provider in providers:
        rel, text = projection(provider, name, one_line(meta.get("description", "")), body)
        written.append(write(out / rel, text, out, force))
        uses = meta.get("uses", [])
        notes.append(f"{provider}: written to {rel}. Not published. " + (f"Confirm {provider} supports: {', '.join(uses)}." if uses else "List what the bot uses (files, schedule, network, code) in bot.json so each target can be checked."))
    return written, notes


def evaluate(bot_dir: Path) -> list[str]:
    """Structural evaluation. It reads files; it does not run a model, so it cannot prove the bot behaves well."""
    import json
    problems = []
    try:
        meta, body = read_bot(bot_dir)
    except BuildError as error:
        return [str(error)]
    problems += [f"unfinished: {p}" for p in check([bot_dir])]
    for section in BOT_SECTIONS:
        if not re.search(rf"^##\s+{re.escape(section)}\s*$", body, re.M):
            problems.append(f"bot.md is missing the section: {section}")
    if "Silence is not approval" not in body:
        problems.append("bot.md must say that silence is not approval")
    if not re.search(r"^###\s+1\.", body, re.M):
        problems.append("bot.md has no numbered workflow stages")
    for field in ("id", "version", "description", "license", "author", "stages", "providers"):
        if not meta.get(field):
            problems.append(f"bot.json is missing {field}")
    if not re.match(r"^\d+\.\d+\.\d+$", str(meta.get("version", ""))):
        problems.append("bot.json version must look like 1.0.0")
    if meta.get("required_secrets") and not all(isinstance(x, str) and SECRET_RE.search(x) is None and "=" not in x for x in meta["required_secrets"]):
        problems.append("required_secrets must hold names only, never values")
    cases_path = bot_dir / "tests" / "cases.json"
    try:
        cases = json.loads(cases_path.read_text(encoding="utf-8"))["cases"]
        if len(cases) < 3:
            problems.append("tests/cases.json needs at least 3 golden cases")
        for case in cases:
            if not (case.get("prompt") and case.get("must") and case.get("must_not")):
                problems.append(f"golden case {case.get('id', '?')} needs prompt, must and must_not")
    except (OSError, KeyError, ValueError, TypeError):
        problems.append("tests/cases.json is missing or malformed")
    if not (bot_dir / "RUNBOOK.md").is_file():
        problems.append("RUNBOOK.md is missing")
    for path in bot_dir.rglob("*"):
        if path.is_file() and path.suffix in (".md", ".json", ".toml") and SECRET_RE.search(path.read_text(encoding="utf-8")):
            problems.append(f"{path.name} looks like it contains a secret value; remove it")
    return problems


def extend(bot_dir: Path, stage: str, after: str = "") -> str:
    """Add a workflow stage to an existing bot, renumber, bump the minor version, and say what to re-export."""
    import json
    meta, body = read_bot(bot_dir)
    stage = " ".join(stage.split())
    if not stage:
        raise BuildError("a stage name is required")
    stages = list(meta.get("stages", []))
    if any(x.strip().lower() == stage.lower() for x in stages):
        raise BuildError(f"the bot already has a stage named {stage}")
    if after:
        names = [x.strip().lower() for x in stages]
        if after.strip().lower() not in names:
            raise BuildError(f"no stage named {after} to insert after")
        index = names.index(after.strip().lower()) + 1
    else:
        index = len(stages)
    stages.insert(index, stage)
    head, _, rest = body.partition("## Workflow\n")
    old_section, sep, tail = rest.partition("\n## Output rules")
    blocks = re.split(r"(?m)^### \d+\. ", old_section)[1:]
    bodies = [b.rstrip("\n") + "\n" for b in blocks]
    names_old = [b.split("\n", 1)[0] for b in bodies]
    contents = [b.split("\n", 1)[1] if "\n" in b else "" for b in bodies]
    if len(contents) != len(meta.get("stages", [])):
        raise BuildError("bot.md stages do not match bot.json stages; fix them before extending")
    contents.insert(index, "\n[fill in: what this stage does, its input and the artifact it produces]\n")
    names_old.insert(index, upper_first(stage))
    rebuilt = "".join(f"\n### {i}. {n}\n{c}" for i, (n, c) in enumerate(zip(names_old, contents), 1))
    (bot_dir / "bot.md").write_text(head + "## Workflow\n" + rebuilt + "\n## Output rules" + tail, encoding="utf-8")
    major, minor, _ = (int(x) for x in str(meta.get("version", "0.1.0")).split("."))
    meta["version"] = f"{major}.{minor + 1}.0"
    meta["stages"] = stages
    (bot_dir / "bot.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return meta["version"]


def tag_it(tag_id: str, kind: str, name: str, tags_file: str | None, label: str | None) -> Path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "installer"))
    import tagstore
    path = tagstore.user_path(tags_file)
    provides = {"bot": {"bots": [name]}, "agent": {"agents": [name]}, "skill": {"skills": [name]}}[kind]
    tag = {"id": tag_id, "provides": provides, "provenance": {"created_with": "tools/capability_builder.py"}}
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
    n.add_argument("--for", dest="providers", default="claude", help="comma list from claude,cursor,grok,codex,chatgpt,gemini or 'all'")
    n.add_argument("--uses", default="", help="comma list of what a bot uses, for example files,schedule,network,code")
    n.add_argument("--out", default=".")
    n.add_argument("--force", action="store_true")
    n.add_argument("--tag", help="add the result to this action tag in your user tags file")
    n.add_argument("--tag-name", help="display name when --tag creates a new tag")
    n.add_argument("--tags-file")
    c = sub.add_parser("check")
    c.add_argument("paths", nargs="+")
    e = sub.add_parser("export")
    e.add_argument("bot")
    e.add_argument("--for", dest="providers", default="all")
    e.add_argument("--out", default=".")
    e.add_argument("--allow-drafts", action="store_true")
    ev = sub.add_parser("eval")
    ev.add_argument("bot")
    x = sub.add_parser("extend")
    x.add_argument("bot")
    x.add_argument("--stage", required=True)
    x.add_argument("--after", default="")
    a = ap.parse_args(argv)
    try:
        if a.command == "check":
            problems = check([Path(p) for p in a.paths])
            for p in problems:
                print("UNFINISHED: " + p)
            print("ok: no unfinished markers" if not problems else f"{len(problems)} problem(s)")
            return 1 if problems else 0
        def provider_list(value: str) -> list[str]:
            chosen = list(PROVIDERS) if value == "all" else [p.strip() for p in value.split(",") if p.strip()]
            bad = [p for p in chosen if p not in PROVIDERS]
            if bad:
                raise BuildError("unknown provider: " + ", ".join(bad))
            return chosen

        if a.command == "export":
            written, notes = export(Path(a.bot), provider_list(a.providers), Path(a.out), allow_drafts=a.allow_drafts)
            for w in written:
                print("wrote " + str(w))
            for note in notes:
                print(note)
            return 0
        if a.command == "eval":
            problems = evaluate(Path(a.bot))
            for p in problems:
                print("FAIL: " + p)
            print("structural evaluation passed (it reads files; it does not run the bot)" if not problems else f"{len(problems)} problem(s)")
            return 1 if problems else 0
        if a.command == "extend":
            version = extend(Path(a.bot), a.stage, a.after)
            print(f"added stage '{a.stage}', version now {version}. Fill in the new stage, then re-run: capability_builder.py export {a.bot}")
            return 0
        providers = provider_list(a.providers)
        written = new(a.kind, a.name, a.description, Path(a.out), audience=a.audience, stages=a.stages, tools=a.tools,
                      model=a.model, providers=providers, force=a.force, action=a.tag or "",
                      uses=[u.strip() for u in a.uses.split(",") if u.strip()])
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
