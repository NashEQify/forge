# The project's glossary (`GLOSSARY.md`)

One `GLOSSARY.md` in the project's root holds the terms settled with the user: the word, what it means here, the words not used for it. It is
created with the first settled term, never empty and never in advance. The boot probe names it in `read-list:` once it exists, so every Buddy
session has the terms in view.

## The file

No file yet: copy this into the project's root, in the project's language, with the settled term in place of the two example entries. The quoted
lines under the title stay in the file: they are the rule for everyone who reads it. A `GLOSSARY.md` that lacks them gets them with the next term.

```markdown
# Glossary

> Use these words with this meaning in replies, specs, tasks and code. An order to an agent copies the entries its subject touches and names
> this file.
> The user or a text uses one otherwise: name both meanings and settle it with the user before work builds on it.
> A term settled with the user is entered at once. A meaning the user changes is rewritten here, and current texts that use the old one are reworded
> to keep saying what they said; a changed requirement needs the user's yes.
> Terms only: no decisions, plans, values or how something is built.

**Order**: a customer's request to buy items; it exists from the moment it is sent.
_Not:_ purchase, transaction

**Customer**: a person or organisation that places an **Order**.
_Not:_ client, account (an account is only the login)
```

## What is a term

- A word of the project's subject whose meaning the user settled: by choosing between two meanings, correcting a use or defining it. An agent's own
  guess is not entered; it is asked first where the result depends on it.
- General programming words stay out unless the project means something of its own by them.
- One or two sentences: what it is, not how it works. Of several words for one thing, one is the term and the others stand under `Not`.
- A word that rightly means two things in two areas gets a heading per area in the same file.
- A term another file of the project already defines gets one line with a link to it, so that the meaning stands once.
- A project that still keeps its terms in a root `CONTEXT.md` renames that file with the next term.

Forge itself keeps no glossary: its terms are defined where they are used (`framework/skill-anatomy.md` and each skill or workflow).

## Source

Matt Pocock's skills at `558baad` (`domain-modeling`, MIT License, © 2026 Matt Pocock); Forge's register of adopted methods.
