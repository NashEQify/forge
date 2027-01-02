---
name: deep-picture
description: >
  Make the best picture Forge can of one matter: researched deeper, drawn by an agent of its own and checked by two
  readers, in the background, in about fifteen minutes. Use when the user asks for a thorough or checked picture
  ("gründliches Bild", "geprüftes Bild") or accepts your offer of one; NOT for the picture of a normal answer, an
  objection to a picture or a wish to improve it (the chat redraws it at once and offers this), a wish for more depth
  that names no picture, a chart of numbers or a screen design (use ux-authoring).
status: active
relevant_for: ["buddy"]
invocation:
  primary: user-facing
disable-model-invocation: false
uses: []
---

Read and follow `framework/work-principle.md` before taking up work.
Resolve this reference against the framework root; retain the consumer CWD.
Without Buddy (plugin): if this session holds no Buddy boot entry, run `python3 <root>/scripts/forge_setup.py offer-check` once, as its own call (`<root>`: two levels above this skill's folder); if it prints a line, pass that offer to the user in one sentence, then continue with this skill.


# Skill: deep-picture

## Purpose

For the few matters that are worth the wait, the user gets a picture they can rely on for a decision: it shows how the
matter really works, goes back to the sources instead of to what the chat believes, and two readers who did not draw it
have checked that it is true and that it is understood. A normal answer gets its picture from the chat itself, within
three minutes (`references/pictures.md`).

## When to call

- The user asks for a thorough or checked picture of a matter.
- The user says yes to your offer of one.

### When not to call

- On your own judgement, because a matter is complex: offer it in one line instead, with time and usage (step 1).
- The user objects to a picture or wants it better: redraw it at once by `references/pictures.md` and offer this.
- The user wants more depth and names no picture: answer.

## Process

1. **Say what happens,** in one or two sentences: that you start now, that it takes about fifteen minutes and
   uses about a million tokens, and that they can go on in this chat meanwhile. Ask only if you do not know which matter
   they mean. Your host has no background call: say that the chat is blocked for that time, and ask first.
2. **Call one agent, the maker** (a general agent, most capable tier of `framework/models.md`), in the background with
   a completion notice where the host offers that, otherwise in the foreground. Its prompt, filled in:

   > You make one picture for one user. Read `<root>/skills/deep_picture/maker.md` and do it whole; `<root>` is the
   > absolute path of the Forge folder, paths it names resolve against it. Skip any session boot.
   > The user's words, verbatim: <every message that belongs to the matter, objections included>
   > What they know already: <what they were told or shown; an earlier picture of it, as a file, with their reaction>
   > Where the sources lie: <paths, pages, devices that may be read>
   > How this chat draws: <the drawing tool's name | Mermaid | table>
   > Work in: <your scratch folder>/deep-picture-<matter>

   Give it no plan of the picture, no number of pictures, no answer of yours to confirm and no limit on effort. Purpose:
   a chat that hands over its plan gets its plan back as boxes.
3. **Look at the return before you show it.** It names the picture files, holds the whole text, the findings of both
   readers, and who looked at the corrections again.
   - Something is missing, or a file does not exist: send the same agent back to that step.
   - The maker could start no agent: call the two readers yourself with the tasks of `maker.md` §4, give their findings
     to the maker, and go on with what it returns.
   - A reader stays missing: say beside the picture, as the first thing, which check it did not have.
4. **Show it,** leaving out nothing:
   1. All pictures, one after the other, unchanged and in their order, with no text between them: what you write between
      two pictures does not reach the user reliably.
   2. Then one closing message with, in this order: a missing check, if there is one; what the sources contradict in
      something you told the user, if anything; the **whole** text of the return, from its first to its last line, word for
      word; last, what you add, marked as yours. It contradicts nothing in the text.

   Before you send it, hold it against the return: does it begin with the text's first sentence, is every paragraph in it?
5. **Close** with the offer of a polished HTML version by skill `diagram-design`, if installed. The user objects to a
   statement: the same agent goes on with their words, verbatim, and a reader looks at the changed places again.

## Boundary

- Not the picture of a normal answer, nor its redraw (= `references/pictures.md`, the chat itself, within three minutes).
- Not a polished file for others to look at (= skill `diagram-design`, if installed).
- Not a screen (= `ux_authoring`), a picture in a project document (= `documentation_and_adrs`) or a map of code
  (= `zoom_out`).

## Anti-patterns

- **NOT** hand the maker boxes, steps, a layout or your answer to confirm. **INSTEAD** the user's words, what they know
  and where the sources lie. Because: it then draws your plan, as shallow as before.
- **NOT** sum up or shorten `text.md`. **INSTEAD** give it word for word. Because: the doubts the readers found are in it
  and nowhere else in the chat.
- **NOT** show the picture as checked when a reader is missing. **INSTEAD** say first which check it did not have.
  Because: the user waited for exactly that and decides on it.

## Red Flags

- The prompt to the maker is longer about the picture than about the user's words.
- The first picture is in the chat and a second file of the return is not.
- No line of the return says who looked at the corrections again.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I have worked the answer out already, that saves the agent time." | It was tried: the agent drew the chat's plan, shallow and without a reader. It has to find the answer itself. |
| "The text is long, I will put it shorter." | In two trial sessions the shortened text lost the doubts the agent had found, and one turned into a fact the user was to decide on. |
| "One picture is enough, I will leave out the second." | The maker drew two because the matter needed two. Show both. |

## Contract

### INPUT
- **Required:** the user's wish or yes; their words on the matter; where its sources lie.
- **Optional:** an earlier picture of it and their reaction.

### OUTPUT
**DELIVERS:** one or more pictures in the chat with their text, checked by two readers; what stays unchecked, named in it.
**DOES NOT DELIVER:** a file for publication, a change in the project.

### DONE
All pictures and the whole text of the return are shown, and both readers' findings were in the return or the missing
check was named first.

### FAIL
- **The maker cannot start agents:** step 3, you call the readers.
- **You can start no agent either:** draw it yourself by `references/pictures.md` and say beside it that nobody else checked it.
- **The maker returns a sentence instead of a picture:** give that sentence; the matter needs no picture.
- **The sources cannot be read:** say which, and ask whether a picture with these places marked as unchecked helps.

## Standalone justification

No existing skill or mode covers it. `references/pictures.md` is the quick way inside an answer, without any second
pair of eyes; Diagram Design, a separate plugin, makes presentable files and checks their geometry, not their truth;
`zoom_out` maps code; `documentation_and_adrs` keeps pictures in documents. Its own output is a picture with the findings
of two readers, its own method the separation of maker, truth and understanding.

## Source

`maker.md` uses ideas from Diagram Design (MIT License, © 2025 Cathryn Lavery); Forge's register of adopted methods.
