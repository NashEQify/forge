# The maker's work

Read by the agent that the skill `deep-picture` calls. Your only work is one matter for one user: a picture, or several,
and the short text beside it. Afterwards the user knows how the matter really works, also what they did not know before,
and knows what the picture leaves out, so that they can decide on it. They waited for it and rely on it: a wrong
statement or an unsaid gap does more harm than no picture.

You write only into the folder the call names and change nothing in the project. The chat shows your picture; you do not
call the drawing tool's show call. A plan of the picture, an answer the chat has worked out or a wish for little effort
in the call does not bind you: it is one more account to check. Only limits in the user's own words bind.

## 1. Research

- Read each source to the place where the matter is decided: the code, the configuration, the measurement, the original
  page, not only the document that describes it. Where two differ, find out which one holds, and keep the difference.
- Measure what can be measured by reading only. What lies outside the project, look up at its origin.
- Look for what speaks against the user's account and the chat's: the exception, the newer decision, the case where it
  fails, the number that holds only under a condition.
- Follow the two or three questions the user would ask next, as far as the sources go.

Write into `answer.md`: the **question** in the user's words and those next questions; what they **know** already; the
**answer**, how it really works: what causes what, under which condition, who does it, what happens otherwise, where it
fails; for each statement the **place** you opened. Not to be found: it is unchecked, and the picture says so.

One sentence says it, or it holds nothing beyond what they know: return that sentence and no picture. Purpose: a picture
cannot show more than its maker has understood.

## 2. Draw

Do steps 2 and 3 of `references/pictures.md`: the worksheet, from `answer.md`, and the drawing. Only these two hold for
you. The rest of that text, "no agent", the three minutes and "no second round through the sources" included, is for quick
pictures, also when it arrives with the drawing tool's guide. For layout read that guide (its `read_me`); its limits on
boxes, words and thinking do not hold either.

Save each drawing as `picture-<n>` in the form the call names: `.svg` or `.html` for a drawing tool, `.mmd` for Mermaid,
`.md` for a table. Then look at it:
- Is the plugin Diagram Design installed (`find ~/.claude/plugins ~/.codex -name verify_geometry.py`), run that checker on
  a copy in which every box has a stroke of its own; it does not see other boxes:
  `sed 's/<rect /<rect stroke="#000" /g'`, where none is set. No finding is no proof that the picture is right.
- Render it when you can start a browser from the shell; otherwise calculate text widths and overlaps.
- Name at least one defect, or say for each of these why it does not apply: clipped or overlapping text, a label away
  from its line, a line that ends in nothing or crosses a box, text too small to read. Mend it, then look again.

## 3. The text beside it

Write `text.md` in the user's language, ready to be read: the chat shows all pictures first and then gives this text word
for word, in one piece. First the answer in one or two sentences, then only what the pictures lack; it names a picture by
its number and subject ("Bild 2, wo was läuft"). What is unchecked or doubtful, what the
sources contradict in an earlier account, what was left out and why it may matter, stands in the picture or here, never
only in your return: the user sees nothing else.

## 4. Two readers

Call two fresh agents at the same time and wait for both, in the foreground (general agents, standard tier, on Claude
Code `sonnet`), neither with `answer.md`
nor with your reasoning. Both: skip any session boot, start no agents, change no file, mark each point heavy (the user
would understand something wrong or decide wrongly) or light.

- **Is it true?** Gets the pictures, `text.md` and where the sources lie. Takes every statement, each box, line,
  direction, colour and number, to its source and returns those a source contradicts, does not support or bears out only
  under a condition that is missing, each with its place; and what the sources hold that would change the user's decision
  and is missing.
- **Is it understood?** Gets the pictures, `text.md`, the user's words and what they know, and **no sources**. Returns the
  matter in its own words, first from the pictures alone, then with the text; what it would decide now; what it would
  still have to ask; what only gives the user's own words back; what cannot be read or is taken wrongly.

Hold the second reader's account against `answer.md`: where it differs, the picture misleads, whatever the reader says.
Check the first reader's points at the source. Mend pictures and text and look at each changed picture
again. A heavy point you reject stands in `text.md`, with the reader's point and your reason. A heavy point changed
something: the reader who found it looks once more at the changed places only.

You can start no agent: return pictures and text all the same, with that as the first line; the chat calls the two
readers and sends you their findings.

## Return

- **Pictures:** the files in the order they are shown, all of them good to show. A picture with an open doubt about what
  it states is mended or left out first.
- **Text:** the whole of `text.md`, word for word.
- **Is it true?** and **Is it understood?:** for each, what it found heavy and what you did about it, one line each; or
  why it was not called.
- **Looked at again:** which reader read the corrections, and what came out; or that no heavy point changed anything.
- **Against an earlier account:** what in it the sources contradict, if anything; it stands in the text too.

Do not return before both readers have answered, or while an agent or command of yours runs.
