# Spec-amendment discipline — a touched passage against its general rule

Step-loaded unit of `skills/_protocols/spec-amendment-discipline.md`. Read it at the pre-edit gate's step 5: as the
author of an amendment to a spec over 1000 lines, before the amendment goes on to a board pass, a verifier or an
implementer; as a dispatched architect (`mode=spec_amendment`); as the board or verifier of such an amendment.

## When it applies

The spec has more than 1000 lines, and the amendment adds or changes a **behaviour passage**: a clause, table row or
hand test case that states what the system does in a case. Wording, a cross-reference, the changelog or a code
location is no behaviour passage. Every amendment counts, wherever it comes from: the one before board pass 1, each
correction between passes, an edit after adoption, an answer to an implementer's question during the build. For such
a spec this holds for a local correction too, which the bounded sweep otherwise keeps local
(`skills/_protocols/spec-amendment-discipline-reconcile.md` §Bounded amendment sweep).

## Author

1. **Passage → rule.** For each behaviour passage the amendment adds or changes, list every case the passage states
   as it will stand, the clauses the amendment keeps included, each by its condition (what is missing, open, unread,
   late or out of range), not by the passage's own terms. For each condition, search the whole spec for a rule that
   already decides it, under any name: start from the rule markers where the spec marks its rules, and the section
   headings, then read the hits. A rule found in the passage's own section does not end the search; record every rule
   the search finds for the condition. Record per condition: the rule's ID and the sentence or paragraph as the spec labels
   it, quoted, then `agrees`; or amend the passage in the same change. Nothing found: `none`, with what was scanned
   and the words searched. A condition whose clause this amendment does not change and that has an entry from an
   earlier version: `unchanged since <version>, entry at <place>`.
   When the general rule is the one that is wrong: change it in this change and run step 2 for it, or record an open
   finding for the decider; never leave the disagreement silent.
2. **Rule → passages.** Extends the sweep's contradiction check by condition: for each general rule the amendment adds
   or changes, search the spec for the passages and hand test cases that state the changed condition, under any name,
   and record each with `agrees`, or amend it in the same change. A test case is compared by its condition and its
   bracket; its expected values are not recomputed.

**Record.** One line per entry: `<passage> | <condition> → <rule ID> „<quote>“ | agrees | amended | none: <scanned,
words> | unchanged since <version>, entry at <place>`. In the change spec next to the caller walk; for an answer during
the build, in the build-log entry of that spec version; without either, in the commit message or review record of that
version; a dispatched architect returns the entries in its edit-list. When an entry surfaced a gap, or a build question
later found one the record missed, note it in the build log. Purpose: a passage written from the case in front of it
misses the rule the spec states elsewhere under another name, and a review of the amended text does not search for it
(observed: seven board passes, three such gaps and a test case found at the code).

## Readers

- **Spec board:** every board pass on such an amendment FAILs before depth is chosen while a behaviour passage changed
  since the last pass has no entry (`skills/spec_board/depth-and-team.md` §1.0).
- **Verifier** (`skills/spec_amendment_verification/SKILL.md` §3, and the build's spec-drift check where it runs on a
  build-time or post-adoption amendment): open each quoted rule at its place and compare it with the passage; an issue
  is a behaviour passage or a case it states (a kept clause included) without an entry, a quote that is not where it
  is cited, an `unchanged` entry whose place does not resolve, an `agrees` the rule contradicts, or a `none` for a
  condition another section decides. A build-time or post-adoption amendment no verifier or drift check reads keeps an
  unchecked record: name it in the build log.
