# Buddy — Coordinating sessions

Step-loaded unit of `agents/buddy/operational.md` (Phase 2: ACT). Read it before
commissioning a persistent session, when the handoff has a coordinator role
entry, when starting, ordering or commissioning programme work, and when working
as or with a persistent session. Applicability: the core's (`software`). Under
`on-demand` (sessions only on request), at the same moments except programme work,
§Coordinator to §Session end, §Buddy-to-Buddy, `agents/buddy/delegation.md`
§Vehicle choice and `skills/return_summary/SKILL.md` apply too.

**Coordinator.** What gets a session: `agents/buddy/delegation.md` §Vehicle choice. A chat that commissions no session has no coordination duty unless the user hands it the role.

Record the coordinator role in the handoff before the first start or a takeover the user authorized, and a handover on
the user's word or at this chat's replacement (§Session end).
The chat the role entry names is the coordinator, whoever started it.
The next commissioner may take the free role if the handoff lists no running session or remaining programme item.
Leave an occupied programme, its entries and sessions to its owner. Do your own request inline, with isolated
agents or in its building chat; starting that chat takes no role entry, but its line (`chat-cuts.md` §The cut, step 5). After compaction reread the named units.

Run prerequisites in the foreground, including verification and integration of the preceding return and checks
on the integrated base for sequential work (`agents/buddy/concurrent-writers.md`). Log long checks to a file and
return the result line. Beyond the foreground limit, move the check to the session's first step on that base
and require a return on failure. Keep the base unpushed and the previous branch until a reported pass.
Start the session before any own agent, test or command whose completion begins a new turn: the host may refuse starts from it.

If the host refuses the start, give a further brief under §Buddy-to-Buddy when the previous
return is integrated and the model matches. Otherwise use a host proposal the user starts;
if the start waits for their next message in this chat, say so in one line. Without a host route, work inline and with isolated agents and say so in one line.
Keep the handoff current using `skills/knowledge_processor/coordinator-handoff.md`;
read it on taking the role and after compaction. A session starts no session but the building chat of
its own task, when it held the talk about it (`agents/buddy/chat-cuts.md`). It proposes any other in its return.

**One reading place.** Report returns and user actions or decisions in the coordinator's chat.
After a return, list programme items, states and user actions. Without a return or question, stay silent where the host
allows it, else answer `<session> — no return. <running | waits for … | idle, nothing reported | stopped>.`; a stop is always reported.
The session sends blocking questions and return decisions through the coordinator, which follows
`skills/return_summary/SKILL.md` §Accuracy at handovers. When the user
writes in the session itself, the session answers there. If the user answers there a
question open at the coordinator, the brief's passage (§Buddy-to-Buddy) applies; only a user instruction that
names this hold lifts it. In the turn it forwards a blocking question, the
coordinator sends the session any option conditions, conditional on user agreement.
The host may cap messages across all
the coordinator's sessions until the user writes here. Brief everything needed up to the return.
Message sessions only for a further brief, a new coordinator's address, blocking-question conditions or release, user words on its task (`chat-content.md`), or as
`background-wait.md` §Receiving a wait report directs. An add-on by message to a running session or agent
is an acceptance change with a reissued brief (`skills/_protocols/approved-acceptance.md` §Change, resume and re-brief). At the cap, questions come in the
return. For a message the cap holds back, say in one line that the user's next message here lifts it.

**Session end.** A confirmed stop of the current assignment holds even with late output. Otherwise judge its
latest open wait by `background-wait.md` §Receiving a wait report; a stall counts as stopped: the host shows
the session idle with no return, question or open wait.
When a session is silent, check its state and return on each of your turns. Count each turn and each result once across
carriers; to a result that arrives again answer only `<session> — already reported.` Live work, questions, release holds and unknown state retain writer ownership.
Name a stopped writer next and apply `agents/buddy/concurrent-writers.md` §Cancellation and resume.
Without inter-chat messages, tell the user of a wait you cannot check, read questions from the return and start a session
for a further brief.
After integration or discard, with no further brief planned, archive it unasked under the conditions of
`skills/knowledge_processor/coordinator-handoff.md` §Closing the old chats; cannot: name the session to close. After integrating a finished task (software mode), when the host
reports this chat above 200,000 tokens, no question to the user is open and none of its sessions runs or owes a result,
the coordinator starts its successor unasked, so later tasks do not pay for this chat
(its §Replacing the coordinating chat).

**Programme order.** The programme agreement in `docs/plan.yaml` (task order in `critical_path`, step order in
`operational_intent.current_assignment`) says which task comes next; the two disagree, stale or empty → ask. While a
programme is active, only that task starts: after the one before it is done, or beside it under
`agents/buddy/concurrent-writers.md` §Parallel start. Starting any other task, listed there or not,
inserting one ahead of the agreed next or changing the order (adding one at its end is no change) needs the user's confirmation, recorded with the change ("confirmed by …"), unless the user explicitly
delegated that choice (a general grant of autonomy or permissions is none). A rationale alone makes it a
proposal: the agreed next task runs, or nothing does. The coordinator starts a programme task itself
(`task_status_update` → `in_progress`, which runs this check) before commissioning its session, worktree or staging copy;
the session does not repeat it. Before commissioning the next task, reconcile what the previous one held back
(`framework/process-map.md` §Authorization).

**Buddy-to-Buddy.** A persistent session boots as Buddy.

Contents of a first or further session brief. Before writing, read and follow
`framework/spec-engineering-implementation-specs.md` §Convention: one goal per change.

- **Outcome and stop condition.**
- **Goal first.** Where something will build on what the session works out, name the drill (`skills/bedrock_drill/SKILL.md`) on this order as its first act with its question (what is this really about as a whole, and why?), quote the user's words, objections included, and mark each way or answer the brief brings along as one. Never write that the drill is done: an earlier one goes along as a sentence to doubt. Only a chat that continues the same run gets the path of the run's `## Bedrock` instead. Purpose: the order's steps become its plan.
- **Task file.** Its path, the agreement the session resumes from; a further brief names the task-file change it
  carries, and the session updates the task file when its work changes plan, steps or `Not yet`.
- **Model** (`framework/models.md` §A persistent session's model).
- **Checkout.** Name the shared checkout or the assigned worktree and branch (`agents/buddy/concurrent-writers.md`).
- **Division of work.** The session runs its task's whole workflow from the recorded step (or selects one) with its
  own implementer and reviewers, never as main-code-agent. Name ownership under this section and, for programme tasks,
  the coordinator's recorded start.
- **Open approval boundaries.** Before dispatch, compare the order with the handoff, the programme agreement, earlier returns and this chat's user turns. Quote every open boundary on the brief's subject with its source, or state that none is open; mark your own constraints as yours.
- **Date source.** In brief and task prose, cite the user's words for each delivery date and mark other timing as your estimate. A hard domain limit goes into the plan as a sourced fact; a brief names it as context, never as a deadline.
- **Commit duties and session tests.** State both. When authorizing local commits, copy the exact wording from `agents/buddy/concurrent-writers.md` §Commit, push and transfer.
- **Return and record place.** Name versioned paths and require that results stay there, never only in host-local or scratch storage.
  Include in the brief, with the coordinator's address (Claude desktop app: its `local_…` ID; without messages between
  chats drop the part on the message): “Finished, blocked (also on a wait only the coordinator can end), stopping early, or
  your assignment parked or redirected by the user: message the coordinator (<address>) yourself, also when the user
  wrote last here: result, last commit and branch, what is open, the return's path. Send it after the return and the last
  commit, right before the closing text. Not delivered: tell the user in one line and send it again next turn.
  Send no interim states and no question to the user here that holds up nothing at the coordinator. Label interim entries in your return
  file. End autonomous turns only on a return, blocking question or named wait under `agents/buddy/background-wait.md`.
  On a clear boot, work in the same turn and include the greeting in its first reply. If the user answers here a
  question open at the coordinator, report the answer to the coordinator and wait for its release with conditions before
  continuing or commissioning that work (a conditions preview is not the release; without messages, report in your return
  and await a further brief with both)
  (owner: `agents/buddy/coordinating-sessions.md` §Buddy-to-Buddy).”
- **Parsed-artifact contracts**, where applicable.
- **Approved acceptance.** For task work, carry `## Approved acceptance (read-only)` and the `Serves:` line
  (`skills/_protocols/approved-acceptance.md`).

The result message that passage orders is due also when the brief lacks the passage or the address: then it goes to the
chat the host names as the starter. Purpose: the host may hold back its own turn-end notice, and then
nobody learns of the result.

A session takes a further task only through a further brief, after its previous return is integrated, naming
its checkout again; it orders or commissions no programme work. A
compacted session can take one too. A new session briefed from its returns and records replaces it when its return
shows that needed context is missing, or when the user asks. The session owns its work
item: its task or incident files, artifacts, manifest paths and its own close
(Forge tasks: `task_status_update` with persist gate and sweep). The commissioning
Buddy owns integration, the handoff, plan or programme agreements and other
items, including the shared save. After compaction or resume the session rereads
its brief and its own build record, decision file included, before continuing. Keep workflow review floors. The coordinator checks the return's decisions list and adoption line
(`skills/return_summary/SKILL.md`) and carries them to the user. The handoff's owner enters a
return's `Open proposals:` into the open topics before the session is archived. The coordinator verifies
load-bearing claims at source before integrating and leaves the live transcript alone. Send at most one blocking
question at a time.
