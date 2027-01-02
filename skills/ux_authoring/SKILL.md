---
name: ux-authoring
description: >
  Design a surface a person operates before it is built: show clickable drafts of its main screen, one recommended,
  let the user choose, and write the choice into a look and an experience contract. Use when the build's UX stage
  fires, or the user asks for a mockup or to design or rework a screen, page, flow or CLI/TUI; NOT for reviewing a
  UX (use spec_board mode=ux) or building the UI (use frontend_ui_engineering).
status: active
invocation:
  primary: workflow-step
  secondary: [user-facing]
disable-model-invocation: false
uses: [spec_authoring, spec_board, frontend_ui_engineering]
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.
Without Buddy (plugin): if this session holds no Buddy boot entry, run `python3 <root>/scripts/forge_setup.py offer-check` once, as its own call (`<root>`: two levels above this skill's folder); if it prints a line, pass that offer to the user in one sentence, then continue with this skill.


# Skill: ux-authoring

## Source

BMAD-METHOD (MIT License, © 2025 BMad Code, LLC); Forge's register of adopted methods.

## Purpose

A person judges a surface by seeing it, not by answering questions about it: asked, they hand the decision back; shown
drafts, they choose and correct. So Forge thinks first, shows drafts that follow from what the surface is for, and
builds what the person chose. It costs them one decision, not one per detail.

The choice is written into two peer contracts, which the spec links, the UX board reviews and
`frontend_ui_engineering` builds from:

- the **look contract**: tokens and components, how it looks;
- the **experience contract**: surfaces, states, journeys, voice, how it behaves.

Both are durable spec carriers (`framework/spec-engineering-implementation-specs.md` §Convention: spec carriers).

## When to call

- The UX stage of a build fires (`workflows/runbooks/build/lifecycle.md`), at `clarify` after the user's yes.
- The user asks for a mockup, or to design or rework a screen, page, flow, or a CLI/TUI interaction.

### When not to call

- Reviewing an existing UX → `spec_board` mode=ux.
- Building or refactoring UI code → `frontend_ui_engineering`.
- A documentation site's pages, text or structure → the `docs-rewrite` workflow; a changed string alone → the
  behaviour spec.

## Process

1. **Scope: drafts or not.** Take the surfaces the change adds or changes; contracts cover these, not the whole product.
   - **Already chosen:** the person chose a draft of this surface for this work: in this talk, in the contracts or
     marked in the drafts file. Use it and go to step 5.
   - **Drafts** (steps 2 to 5): a new interface, screen or page, or one whose arrangement or steps clearly change.
   - **No drafts:** any other change, such as a field, a column, a state or a single moved element, and a dialog,
     settings window or further command that is not itself what was ordered. It follows the look and arrangement that
     are there; go to step 6 for the rows it touches.

   **One look per product.** It is settled when a look contract exists, the project's rules, intent or an ADR name a
   design system, or the product already has surfaces: then every draft is drawn in it, until the person asks for a
   new look. Otherwise it is free, and the drafts settle it. The terminal style (`frontend_design_tty`) is taken only
   when the person asks for it or the project uses it, and then it is the look: no other style source is added.
2. **Read before you draw.** From the goal and the confirmed summary of the work, the person's own words on this or a
   sister surface (tasks, specs, contracts, history), and the code, settle: who operates it, in which situation, what
   for, on which device, and which content it really shows. Their words on wording and arrangement hold; names in the
   project are used verbatim. Ask only what you cannot look up and what would make you draw something else: one
   question per message, with your recommendation.
3. **Draw two drafts of the main surface,** the one where the need is met; three when a third arrangement is really
   another way to work. An order for "one page" names the result, not the number of drafts. They differ in what stands where and how it is used, never only in colour or type. Fitting the
   purpose comes before being original.
   - **Who draws:** call the skill `frontend-design` with the goal, the operator, the real content, a settled look as
     a fixed limit, and "drafts only, no product code". Not available: draw
     yourself: colour, type and form from the settled look, else from the subject and its users, with one accent colour,
     readable contrast and none of the stock looks (purple gradients, rows of identical rounded cards, cream ground with
     a serif headline). Is the look the terminal style, `frontend_design_tty` gives it and `frontend-design` stays out.
   - **Form:** one self-contained HTML file, `docs/specs/ux/<product>/drafts/<date>-<surface>.html`, without anything
     loaded from outside. The drafts are switchable, each named by what sets it apart. Content is real or realistic and
     marked as example; the main action can be clicked in every draft. A terminal surface is shown as sample output
     and input in the same file; a native one is sketched in its platform's look.
   - **Look at it yourself** before the person does: render every draft, and the recommended one at phone width when a
     phone is a possible device. Mend what is cut off, covered, contradictory between drafts, or ordered against its
     purpose. Cannot render here: say that nobody has looked at it yet.
4. **Show, and get one decision.** Open the file for the person, or show pictures of it (what the host can show:
   `architecture-documentation/07-tool-integrations.md` §Pictures in the chat); a path alone is the last resort. The reply
   has these parts, in this order:
   1. one line per draft: what sets it apart; for a reworked surface also what it has today and the draft leaves out;
   2. which one you recommend and why;
   3. one line, in their language, `Drawn with:` the skill `frontend-design`, the terminal style, or Forge itself because `frontend-design` is
      not installed here;
   4. the question which one. End the turn. They may pick, mix or change; mark the choice in the drafts file.
   - A mix or a change is drawn into the file and shown before the build. It needs no second yes, unless drawing it
     raised a choice they would notice later.
   - Handed back ("you pick", "just build it"): take the recommended draft and put it on the decisions list
     (`skills/return_summary/SKILL.md` §Decisions I took for you).
   - No person can answer: prepare the drafts, leave the step open and build nothing that hangs on the choice.
   - Only a mockup was asked for: the choice ends it.
5. **Derive the rest from the chosen draft.** Further surfaces, states, journeys and wording follow its look and its way
   of working; ask no question per slot. What the person would notice later and the draft did not show (a further
   screen, a missing confirmation) is named in one line each with the reply that reports the contracts. What
   cannot be undone or costs them something is asked before it is built.
6. **Write the contracts.** When opening the two files, filling a slot or writing the closure table: read and follow
   `skills/ux_authoring/contracts.md` (the files, their slots, the source tag, the closure table). Then close the
   surfaces: every stated need has a surface and a journey step that delivers it, and every surface serves a stated
   need; one that serves none falls out.
7. **Hand on.** Link both contracts from the behaviour spec's header; without a spec, name them in the task file. A
   behaviour the experience contract promises (a state transition, a confirmation, an error path) gets its matrix row in
   the behaviour spec (`skills/testing/SKILL.md` §Test design from the change). Then the board reviews the contracts
   with the behaviour spec (`skills/spec_board/SKILL.md` §Process — mode ux). No board on the route: the code
   review's brief names both contracts and asks for each empty, loading, error state; DIRECT: its path's. A brief that builds a covered surface
   names both contracts and the chosen draft (`skills/_protocols/mca-brief-template.md` §UX contracts).
8. **After the build, compare.** Open the built surface in the state the draft shows, at the same width, and put its
   picture beside the draft's. A difference nobody decided is mended before the review; what a contract added (a
   confirmation, a state, an accessibility requirement, a later decision) stays. Show the person the built surface
   beside the draft and name each difference that stays, with its reason. A later fix that changes the surface is
   compared again.

## Red Flags

- Questions about colour, layout or flow sent to the person in place of a draft.
- Drafts that are one arrangement in several colours.
- A draft with invented filler where the project holds real content.
- A draft shown that you have not looked at, without saying so.
- A new look drawn for a product that has one.
- The build reported done without the built surface beside the draft.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll ask what they want first, then draw." | Without a picture they hand the decision back. Ask only what you cannot look up and what would change the draft. |
| "One good draft is enough." | A single draft is rated higher and criticised less than one among several; the person agrees instead of choosing. |
| "The look is settled, so nothing needs drawing." | The look says nothing about what stands where. A new arrangement gets drafts, in that look. |
| "It's a small change, drafts are overkill." | Right, where arrangement and steps do not clearly change: step 1 sends it to step 6. |
| "The contract has everything, the draft is done with." | The person chose the picture, not the table. The build and the comparison use both. |

## Contract

### INPUT

- **Required:** the change's goal, request and acceptance; the surfaces it adds or changes.
- **Optional:** existing contracts, the behaviour spec draft, UI code, the project's design system, the person's own
  sketches or mocks (one they made is itself a draft: draw from it, not past it).

### OUTPUT

**DELIVERS:**
- The drafts file with the chosen draft marked.
- `look.md` and `experience.md` per `contracts.md`, every slot filled with its source tag, `n/a: <reason>` or
  `open: <question>`, and the closure table.
- After the build: the built surface beside the draft, with the differences that stay.

**DOES NOT DELIVER:**
- No UX review → `spec_board` mode=ux.
- No product UI code → `frontend_ui_engineering`.

### DONE

- The person chose a draft, or handed the choice back in their words; or step 1 named the change as one without drafts.
- Both contracts are written and linked; the closure table has no gap without an answer or a ruling.
- After the build, the comparison has been shown.

### FAIL

- **Retry:** the person rejects all drafts → ask the one thing that was wrong with them, draw again from that.
- **Escalate:** the choice contradicts the acceptance or another contract → back to the spec interview or a Council.
- **Abort:** the person declines the UX stage → the route record states it, and the behaviour spec carries the
  surfaces without contracts.

## Standalone justification

`spec_authoring` writes behaviour specs and has no UX slots; the board in mode ux reviews a UX but draws none;
`frontend_ui_engineering` builds from a design and authors none; `frontend-design` designs and builds a page but
knows neither the build's goal and choice nor the contracts. Getting a surface chosen by sight and carrying the choice
into the build is its own method.
