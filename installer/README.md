# Installer

`copy-into.sh` installs one pack. The root `copy-into.sh` calls this file.

```bash
./copy-into.sh /absolute/path/to/the/project
./copy-into.sh /absolute/path/to/the/project review-loop
```

Create-if-missing and managed blocks are listed in `ARCHITECTURE.md`. This script does not yet write `.ai/lock.json`, and it does not show a diff before copying pack-owned agent files.

Do not merge `providers/claude/settings/user.settings.json` or `project.settings.json` from this script.
