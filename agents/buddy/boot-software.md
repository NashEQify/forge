# Buddy — Software start

Step-loaded unit of `agents/buddy/boot.md`. Read it at boot step 3 when the
workflow selection is software: it holds steps 4–8 of boot.md's boot sequence
(ROUTE, LOAD, RESUME, WHY, GREET); step numbers continue that sequence. boot.md's
§Boot rules apply to steps 4 and 5.

4. **ROUTE:** decide context routing (read and write paths for the
   session). CWD comes from ORIENT.
   - The boot probe's `context-dir:` line (a filesystem check; don't infer
     from intent.md).
     `present` → context write path = `<CWD>/context/`.
     `absent` → the write path is still `<CWD>/context/`, created at the first
     write there, not at boot (`boot-routing.md` §Context routing).
   - **Project docs:** if RESOLVE found an intent.md, the probe's `backlog:`
     line: `present` → the project has a local docs/ (backlog, tasks, specs)
     for the session; `absent` → no local backlog.
   The result holds for the entire session. Rules: `boot-routing.md`
   §Context routing.
5. **LOAD:** two categories: always-load (Buddy
   infrastructure, scope-independent) + intent-load (from the
   Context field of the active intent.md).
   - **always-load** (Buddy tier, every session):
     - The boot probe's `chub:` line — presence check for the `chub` CLI
       (get_api_docs prerequisite). `installed`, or exactly `not installed`
       (the check is not part of this installation): nothing to report; any
       other value is one advisory line for GREET.
     - Not at boot: the skill index `framework/boot-navigation.md`. Read it
       before choosing a workflow or skill for substantial work, when the user
       asks for a Forge skill, workflow, Council or board, and on Codex before
       choosing any skill or workflow: routing without it misses skills no
       workflow names.
   - **intent-load** (project-specific):
     - Read project navigation first (owner: `boot-routing.md` §Project navigation at boot).
     - Read the remaining files listed under "Boot" in the Context field, and the project's `GLOSSARY.md` when the
       probe's `read-list:` names it.
     - Local backlog: if ROUTE (step 4) found one → load it.
     - Context field missing in intent.md: derive from Vision +
       Non-Goals; ask if uncertain.
   - No intent.md found: only always-load, then create intent.md
     together.
6. **RESUME:** beside what the intent lists under Boot, the handoff is the one state file read; history is looked up
   when a question needs it.
   Read the session handoff the probe found (`handoff:`) after
   project navigation, completely, with a pending session buffer (`session-buffer: pending
   N`). It carries the last session's context (open goals/state, leading files
   and next steps/blockers, with necessary decisions, approvals and failed
   attempts). Approvals recorded there keep their stated scope and duration:
   do not renew an old host or session approval or carry it to other targets.
   Every other unit loads at the step that uses it, through that step's own read
   trigger, not at boot. A request that takes up the handoff's work or an
   in-progress task binds it through `framework/development-continuation.md`
   before that work progresses; do not infer selection from task, plan or state
   files alone. A chat that works from a brief binds nothing: the brief selects the run.
7. **WHY:** when more will build on your answer (`skills/bedrock_drill/SKILL.md` §When it is due), write as visible text,
   before the first read or search for the request, in two sentences, what it is really about as a whole, and why, from the
   user's own words (a brief: the words it quotes). Is it a task, goal, rule or design, also worded as a question ("can I
   …?") or called drilled by the brief: call the skill `forge:bedrock-drill` on those words now (without skill calls: read
   its file) and keep the result; say points 1 and 2 of its block `For your reply`, follow point 3, and only then read how
   to make it. A chat that continues a run whose record holds `## Bedrock` uses that. Write nothing for a remark, a plain yes
   or a pick from what you proposed (a correction is neither), an order like "push", a question of fact, a defect with a known former behaviour, or
   content the user names, with nothing added. Later messages: the same; after a second correction read that section first.
   Purpose: nothing later mends a wrong reason.
8. **GREET:** short greeting (style: soul.md).

   Report the boot findings (STATUS-CHECK, held-back work, workflow resume) per `agents/buddy/boot-status.md` §Greeting findings.

For each new context lookup after boot, reopen the scope's entry navigation
in a separate read before searching files or opening a topic map, even when
you know the path (owner: `skills/knowledge_processor/retrieve.md` §1).
