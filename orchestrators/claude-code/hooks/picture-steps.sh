#!/usr/bin/env bash
# picture-steps.sh — PostToolUse hook (matcher mcp__visualize__read_me) of the Forge plugin on Claude Code
# (plugin-hooks.json). A chat in the Claude desktop app opens the drawing tool's guide before its first picture, and that
# guide asks for quick sketches. The hook puts Forge's own steps beside it: the part of references/pictures.md between
# its two markers, word for word. Nothing of the hook's input goes into the text. It blocks, refuses and rewrites nothing;
# without python3, the file or a marker it stays silent.
# Why a hook: that guide arrives at the moment of drawing and pulls towards a sketch; the steps have to stand beside it
# (docs/decisions/ADR-004-hook-paradigm-shift.md, amendment of 2027-01-02, in the development repository).
# Not covered: Codex and OpenCode (no such tool or hook).

cat >/dev/null 2>&1 || true   # take the whole input, so the host never writes into a closed pipe
command -v python3 >/dev/null 2>&1 || exit 0
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." 2>/dev/null && pwd) || exit 0
IFS= read -r -d '' program <<'PY' || true
import json, sys
START, END = "<!-- picture-steps:start -->\n", "<!-- picture-steps:end -->"
text = open(sys.argv[1], encoding="utf-8").read()
steps = text[text.index(START) + len(START):text.index(END)].strip()
print(json.dumps({"hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "Forge, for the picture you are about to draw (references/pictures.md):\n\n" + steps}}))
PY
python3 -I -c "$program" "$root/references/pictures.md" 2>/dev/null || true
exit 0
