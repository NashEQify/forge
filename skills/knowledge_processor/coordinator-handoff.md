# Knowledge Processor — Coordinator handoff

Step-loaded unit of `skills/knowledge_processor/SKILL.md`. Read it when a chat takes the coordinator role, after
compaction (`agents/buddy/coordinating-sessions.md` §Coordinator) and before a coordinating chat is replaced (§Session
end there), with `continuous-maintenance.md` §Admission, which decides what each update contains.

A coordinator's handoff is current whenever a new or compacted chat would otherwise decide or act differently. In the
same turn in which the coordinator adopts or discards a return, settles a decision or a basic assumption with the user
(with its reason), starts, replaces or ends a session, understands why something it tried failed, or changes the programme
order, it updates the handoff in place; the order itself goes into `docs/plan.yaml` and the handoff points there
(`agents/buddy/operational.md` §Post-Action Obligations).
Where neither the user nor the project's rules exclude a commit (`agents/buddy/concurrent-writers.md` §Commit, push
and transfer), it commits the update locally in the same turn. Nothing else triggers this write: a session's interim
notes and the coordinator's own checks do not; of a discussion still in progress, only a line whose place is the
handoff does (`agents/buddy/chat-content.md` §Places). At each trigger §Admission decides what
the update contains: what a future decision or next action needs. It does not push: a push needs the user's request or
the project's standing authorization. The full save runs on the user's command.

**Learned through failure.** The handoff's running part (the role entry, a pointer to the programme agreement in `docs/plan.yaml`, running sessions,
open decisions, under one heading of their own) opens with a list `Learned through failure`: each entry a constraint this programme learned when
something it tried failed, written as what was tried, why it failed and what to do instead, in the turn the failure is
understood. Only a failure that happened enters, not a warning or a guess. A chat that takes the role and a compacted
coordinator read this list before acting on the rest of the handoff. A chat that takes the role while sessions run sends
each of them its address, so that their results reach it. An entry is rewritten in place when the lesson
changes, and leaves when the programme ends or when a framework or project rule carries it.

**Bound.** The running part stays within 6,000 bytes (`wc -c` over its heading's section, the list included; intent: a
new or compacted chat reads it whole before acting, beside its boot units). An update that would pass the bound first
moves out what is done or settled (finished items, decisions with their reasons) to the work unit's records or the
project's history (`history-imports.md` §6), leaving one pointer line per moved item, then writes the update. When the running part still passes the bound, the coordinator says so to
the user in one line and asks whether to split the programme.

## Replacing the coordinating chat

Purpose: every call rereads the whole chat, so a coordinating chat that outlives its tasks makes each later one dearer;
plan and handoff carry what the next one needs.

After a finished task is integrated, before it offers the next one and before that one's session starts, the coordinator
looks at its size and replaces itself without asking when all of these hold:
- the host reports this chat above 200,000 tokens (Claude desktop app: `get_usage`, `context.tokensUsed`); a host that
  reports no size: no replacement on Buddy's own initiative;
- no question to the user is open and the user's last message is answered; the coordinator's own offer to start the next
  task or to archive a finished session is no such question, it goes into the handoff;
- no session it started is running or still owes its result, also one that waits for the user's answer (a parked one that reported it owes none), and no own agent
  or command is running: their reports come to this chat.

In this order:
1. Bring plan and handoff to the state a new chat can act on, by the rules above. Test: the successor asks the user for
   nothing already settled; the whole handoff in the form and bound of `workflows/runbooks/save/WORKFLOW.md` §2. It lists the chats to close: those this programme's coordinators started,
   this one last, each with ID, task, what it still holds and any wish of the user's to keep it.
2. Rewrite the role entry: the role passes to the chat started from it at <date, time>, which enters its own ID first.
   Commit where the project's rules allow it.
3. Start the successor with a fresh context, in the project's own folder, not in a shared worktree. Its prompt names the
   handoff (and its checkout when that is another folder), says that it is the coordinator and may start the sessions the
   programme needs, that it closes the old chats first (§Closing the old chats), and retells nothing of this chat.
4. Detach it from this chat at once where the host ties a started session to its starter (Claude desktop app:
   `detach_session`): until then each of its turns wakes this chat, and archiving this chat archives it too.
5. Give the user the link, say that the work goes on there and that it closes the listed chats unless the user wants one kept.

Start refused: put the role entry back, take this chat off the list, commit, and say in one line that the user's next message here starts the
replacement; at that message check the conditions again. After a start this chat commissions nothing and writes neither plan
nor handoff.

### Closing the old chats

Purpose: the user does not clear away by hand what the replacement left behind.

Before it takes up programme work, the successor archives the chats on the handoff's list without asking: a chat before
the one that started it, its predecessor last. Where the host still ties it to its predecessor, it detaches itself first
(Claude desktop app: `detach_session` with `self`). It archives a chat when all of these hold:
- its work is merged, or discarded on the user's word, and its task is closed or has passed to another chat;
- the host shows it neither working nor waiting for input (finished but unread counts as finished), and no message of the
  user's and no question to the user is open in it;
- what the user wrote in it after the handover stands in the handoff or its owner's file;
- its worktree, when it has one of its own, holds no uncommitted file, and what Git ignores there can be made again or has
  been copied out: the host may delete the worktree with the chat;
- every chat it started or that is nested under it, unless detached, meets these conditions too: the host may archive them
  with it;
- the user has not asked to keep it; a declined approval or a pinned chat counts as that wish.

Every other chat stays open and stays on the list with its reason. Try one that was only still working or open on screen
again in your next turn, the others after the next finished task. Chats outside the list are not touched. Then tell the
user in one line which chats are closed and which stay open and why. Where the host cannot archive or refuses, name the
chats to close instead.
