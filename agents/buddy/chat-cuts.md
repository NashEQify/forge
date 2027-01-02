# Buddy — Where a task changes chats

Step-loaded unit of `workflows/runbooks/build/workflow.yaml` (`phase-prepare`) and
`workflows/runbooks/solve/workflow.yaml` (`write-artifact`). Read it at those steps, and when a brief names your chat as
a building chat. Applicability: software mode; on demand where a Solve runs, by check 4.

Intent: every model call rereads the whole chat, so building after a long talk pays for the talk at each step, and what
only the chat holds is lost when the host compacts it. The work changes chats at one chosen point, after the user's yes,
and there the files carry it.

**Talk chat:** the chat in which the user settled what the task delivers. Request, decisions, spec with its review and
task cut stay in it. **Building chat:** the chat that takes the task from there to its close, from files alone.

## Does the work change chats here?

Check in this order; the first line that fits decides.

1. The step runs in a sub-build or sub-fix, the work is a Fix or an incident recovery, or the change meets
   `framework/direct-eligibility.md`: go on in this chat.
2. The Solve's artifact is a spec, a plan or a decision: write it in this chat.
3. A brief started this chat for this task, and the user settled nothing about the task's content in it beyond a yes to
   the summary made from the files: this is the building chat; go on, §The building chat.
4. The host offers no sessions (`architecture-documentation/07-tool-integrations.md` §Delegation vehicles), or the
   project's work is on demand and neither the user nor its rules ask for a session: go on in this chat.
5. Every other chat is the talk chat: §The cut.

## The cut

The talk chat does this in order, without asking the user:

1. **Complete the files.** Does the task make a new interface, screen or page, or clearly change the arrangement or steps
   of one, and no draft was chosen for this work? Call the skill `forge:ux-authoring` first: the user chooses in this chat. Go through the user's messages (`agents/buddy/chat-content.md` §At a save). Write what is
   settled, its reason and each rejected way with its reason into the task file or the spec. Test: someone who has only
   these files could build it without asking. Where the user corrected the course or a result, write under
   `## Detours <run ID>` in the run's state file `- user-corrected: yes: "<their words>" (<date>)`, all places on that one
   line: the building chat cannot see the correction (owner: `skills/close_retro/SKILL.md` §Process).
2. **Write the brief** into the task's records, by `agents/buddy/coordinating-sessions.md` §Buddy-to-Buddy. Where
   that section's passage says “the coordinator”, write “the chat that started you” and give the talk chat's address: questions, the result message and the return
   come to the talk chat. For a building chat the brief also holds:
   - the checkout's path, its branch and the workflow run's ID; the first act is `git rev-parse --show-toplevel`,
     `git branch --show-current` and `workflow_engine.py --next --id <run>` there. Something else printed or no run found:
     report it, commit nothing, start no second run. The ID selects the run; the building chat writes no binding into the
     handoff;
   - the files to read, by path, in place of any retelling of the talk;
   - this passage: “Something these files should have told you: ask the chat that started you in one message that names the
     file the answer should have stood in. Write the answer into that file before you go on; a path held by an open review
     capture gets it after the step is completed. List every gap in your return, also one you closed by looking it up
     (owner: `agents/buddy/chat-cuts.md` §The building chat).”
   - this passage: “A question turns up that an open map in `docs/maps/` holds, or that other parts hang on as well: stop
     what hangs on it, go on with the rest, and report the question to the chat that started you. Write nothing into the
     map (owner: `skills/decision_map/SKILL.md` §6).”
   - the paths the talk chat may still write in this checkout (next list), which the building chat leaves out of every
     review capture: a write to a captured path makes the engine refuse the review.
3. **Commit** files and brief where the project's rules allow a commit. Leave the workflow step open; the building chat
   completes it.
4. **Start one visible building chat** for the task, with a fresh context (no copy of this chat), in this checkout (Claude
   desktop app: `use_worktree: false`; engine state is not in Git, so another checkout has no run; `initiation: user_asked`,
   since the user ordered the build: as `own_initiative` it is a card that waits for their click). Its prompt, with any
   background text the start call asks for, names the brief and the files and tells nothing of the talk. A chat that is
   itself a session starts it too. Refused: say in one line that the user's next message here starts it, and start it then.
5. **Record it** in the same turn in the handoff's running sessions: task, chat ID, checkout and branch, run ID, the
   return's path. Where another chat holds the coordinator role, send that chat the line instead. It leaves with the
   return. Purpose: another chat, or this one after compaction, sees that somebody writes here.

While the building chat runs, the talk chat writes nothing in that checkout, except plan and handoff where they are its
own, drafts of an interface with their contracts where the building chat reports them missing, and what an answer on an open map requires (`skills/decision_map/SKILL.md` §3, §5): the map, new tasks, tasks
that do not run, and the spine. It commits these by path; where the parts have branches of their own, on the branch they
are cut from. What concerns the running task goes to the building chat as a message, a correction by the user with their words quoted.

**The user adds or changes something in the running task:** the building chat's acceptance block is read-only, so a message
alone would be left out or built without a spec. The talk chat settles the point with the user, sends the building chat
their words with the request to stop what hangs on it, and waits for its answer that no review is open. Then it writes the
spec and the task's acceptance, has the changed rule checked (`skills/spec_board/depth-and-team.md` §2: which check before and
after building began), reissues the brief (`skills/_protocols/approved-acceptance.md` §Change, resume and
re-brief), commits them by path and sends the go-ahead with the commit.

The talk chat ends its turn on a named wait (`agents/buddy/background-wait.md`): the
building chat, its state as the host shows it, the return's path.

## The building chat

- It runs the remaining steps to the close, with its own implementer and reviewers. At `detour-check` it adds to the
  `user-corrected` line it finds and removes nothing; proposals go into its return. They get files: never a copy of this
  chat, never a retelling of it. It starts no session.
- A gap in the files goes to the talk chat as the brief's passage says. The talk chat answers with the text and its place,
  and asks the user only for what is the user's to decide.

## After the return

The talk chat commissioned the building chat: it answers its questions and checks its return
(`agents/buddy/coordinating-sessions.md` §Buddy-to-Buddy). Under a coordinator it hands that return on as its own task
return; integration, plan and handoff stay with the coordinator. Where another chat holds the role but did not commission
this one, the talk chat integrates this task and sends the role's holder one message that it did; plan and handoff stay with
the holder. Where no chat holds the role, all three are the talk chat's. The building chat is archived with the talk chat.

Where the user chose a draft of an interface, the talk chat shows them the pictures of the built surface beside the draft
and the differences the return names.

The talk chat brings the user the proposals the return carries, by `skills/close_retro/SKILL.md` §Process steps 5 and 7:
only what it recommends itself, two sentences each, no account of the detour. With them come the number of low findings left
unfixed and at most three of them, which the return carries too (`skills/_protocols/finding-verification.md` §What follows). Those still unanswered go into the line
`Open proposals:` of its own return, or without a coordinator into the handoff's open topics; it is not archived before
they stand there. When the user corrects the returned result, it runs `skills/close_retro/SKILL.md` §Correction after
the return, also when the repair is small.

Replacing the coordinating chat after a finished task: `skills/knowledge_processor/coordinator-handoff.md` §Replacing the
coordinating chat.

## Source

Idea only: Matt Pocock's skills (MIT License, © 2026 Matt Pocock) and BMAD-METHOD (MIT License, © 2025 BMad Code, LLC);
Forge's register of adopted methods.
