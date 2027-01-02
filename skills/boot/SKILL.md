---
name: boot
description: >
  Start Buddy, Forge's orchestrator, in a session that loads Forge as a
  plugin. Use when the project's AGENTS.md asks for the
  forge:boot skill before the first answer.
status: active
invocation:
  primary: user-facing
  trigger_patterns:
    - "run the forge:boot skill"
    - "Forge: start Buddy"
disable-model-invocation: false
cc_wrapper: false
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.


# Skill: boot

The project's `AGENTS.md` asks for this skill with the line
"Forge: start Buddy. Before the first answer, run the forge:boot skill and
follow the boot entry it returns."

1. If this session's context already holds the `BUDDY-BOOT REQUIRED` entry,
   the boot is running: do not start it again, follow that entry.
   After a compaction, when Forge's reread list did not arrive by itself, run step 3 with `--after-compaction` added
   and reread what it prints, one call per file; then go on with the work. That is no new start: no greeting. Purpose:
   the compaction removed the rules, and a summary does not carry them.
2. The framework root `<root>` is the directory that holds `.claude-plugin/`,
   two levels above this skill's folder (`<root>/skills/boot`). Take the
   absolute folder from the skill listing the host shows.
3. Run, as its own call:
   `python3 <root>/scripts/user_scope.py --framework-root <root> --boot-entry`
4. Follow what it prints before the first answer. In a project with the activation line that is the boot entry: it
   names the soul, the files to read and the boot sequence. Without the line it is a short notice: do not boot, pass
   its offer to the user and answer without Buddy. If the command fails, say so first in your first answer; then boot by
   `<root>/agents/buddy/boot.md` only when the project's `AGENTS.md` (in the working folder or a parent up to the Git
   root) carries the activation line, otherwise answer without Buddy.
