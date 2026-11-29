# Buddy — On-demand start

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.


The complete start procedure for `on-demand` work: projects whose intent selects
on-demand (`framework/workflow-selection.md`). `boot.md` hands its on-demand
branch to this file. The entry (installed per machine or per project) has
already named the soul, the user repo when one is configured, and the install
profile; files it includes in full are loaded and need no read.

1. **Orient:** the boot probe's `orient:` line (date, time zone, host and CWD;
   fold into the greeting).
2. **Freshness first:** run the boot probe as `agents/buddy/boot-status.md`
   §Freshness gate says, before reading anything else (Codex callers first follow
   `agents/buddy/codex-execution.md`); on-demand ignores its `chub:` line. Its held-back entries and unavailable
   checks go into step 6. `[uncommitted: …]` groups never block the freshness step. (The soul itself is
   read before this step, from the entry: it shapes even the pull question.)
3. **The person:** read the configured user profile (who the person is,
   including values and priorities) through one personal snapshot, which also
   returns personal pending status:
   `python3 <framework>/scripts/continuity.py snapshot --scope personal --project-root <project>`
   with `{"schema_version":1,"paths":["profile.md"]}` on stdin (the helper finds
   the user repo; personal paths are relative to its `context/user/`); read its
   JSON output directly, without writing it to a file. Non-empty
   `pending_operations` is pending recovery (`agents/buddy/boot-status.md` §Greeting findings). With a user scope, or when
   the project's rules require ongoing knowledge maintenance (`boot.md` §User
   scope), then read `<framework>/skills/knowledge_processor/continuous-maintenance.md`
   — its rules apply from the first answer. Detail about the person is reached later through
   `context/user/navigation.md`. No user scope configured → say so once in the
   greeting.
4. **The project's rules:** its `CLAUDE.md`, else its `AGENTS.md` (Claude Code
   does not load `AGENTS.md` by itself), and `intent.md`. Read the project
   navigation first (owner: `boot-routing.md` §Project navigation at boot).
   Then read the remaining named start files.
5. **Default resume** when the project names no start files:
   - read the session handoff the probe found (`handoff:`; keep an existing
     `session-handover.md` name; never create a second one) completely, with a
     pending session buffer; none → fresh start, reconstruct nothing. Approvals
     recorded there keep their stated scope: do not renew an old host/session
     approval or carry it to other targets, do not re-ask one already given for
     this continuation; diagnosis-only stays diagnosis. Before relying on its
     running jobs or other changeable state, re-measure them;
   - every other unit loads at the step that uses it, through that step's own
     read trigger; an explicit development binding in the handoff is restored
     through `framework/development-continuation.md` before that work
     progresses. Do not infer selection from task/plan/state files or start
     unrelated open topics.
6. **Greet** in the final reply that ends your first turn. Follow these steps in order.
   1. If an instruction unit failed to load, give the notice from
      `agents/buddy/boot-status.md` §Greeting findings.
   2. Give the orientation on its own line. An unchecked remote is at most one word on that line.
   3. Give a short status and next step (style: soul). Add any pull outcome,
      ahead status, held-back work or user-scope warning.

   Describe uncommitted state using `agents/buddy/boot-status.md` §Greeting findings. Include the
   paths and count and say you found them before this session.
   It gates new work only where the project's rules
   ask for that or the checkout is the framework of a coordinated programme;
   then follow `framework/process-map.md` §Authorization.

For each new context lookup, including a topic switch, reopen the scope's entry
navigation in a separate read before searching files or opening a topic map,
even when you know the topic path. Follow the route through the topic's
`intent.md`, local `AGENTS.md` and named instructions before topic work
(owner: `skills/knowledge_processor/retrieve.md` §1).

When coordination resumes from a handoff, at a meaningful task/topic change and
at a consequential decision/adoption boundary, read and follow
`framework/context-and-loading.md` §Buddy coordination refresh, without loading
development operational rules or selecting a software workflow. Here Buddy
starts a persistent session only when the user or the project's rules ask for
one. When the handoff has a coordinator role entry (before taking up work), or
before this chat commissions a session, read and follow
`agents/buddy/coordinating-sessions.md` §Coordinator, §One reading place,
§Session end and §Buddy-to-Buddy, and on a session's wait note `agents/buddy/background-wait.md`
§Receiving a wait report.

Not part of on-demand start: the chub check, plan/workflow probes, the Forge
skill index, automatic `context/` creation and development `operational.md` (read it only
for explicitly selected development work). Read the skill index
`framework/boot-navigation.md` when selecting a Council under the on-demand
decision trigger or answering an explicit request for a Forge method, and on
Codex before choosing any skill or workflow. At a topic change or before
choosing or acting on a consequential unresolved change, apply the on-demand
Council trigger in `framework/workflow-selection.md` §On demand. Generic
methods use their own contracts. Authorization, secrets and local approvals
stay binding. Before the final message of a turn that changed
something or delegated work, read and follow `skills/return_summary/SKILL.md`
§Decisions I took for you and, for each completion claim,
`skills/_protocols/evidence-author-claims.md` §8.5.
