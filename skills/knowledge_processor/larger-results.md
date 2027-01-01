# Knowledge Processor — filing a larger result

Step-loaded unit of `skills/knowledge_processor/SKILL.md`. Read it when a whole result is worth keeping beyond the
conversation: research, a comparison, a position against the field, a solved problem, insights from an interview. A
single fact goes through §2–§5 of the skill, not here. Call it after a research or solve session, before a save or when
the context runs full while such a result stands only in the chat, and when the user asks for it.

1. **List the results** in the conversation that are more than single facts. None: say so and stop.
2. **Place each one.** The project's own rules or navigation come first; otherwise:

   | Result | Place | File name |
   |---|---|---|
   | Research, comparison, evaluation | `<active context>/research/`, for Forge itself `docs/research/` | `<topic>-<year>.md` |
   | Position against the field (consensus, comparison matrix, where the project stands, what to take over or avoid) | same | `sota-<topic>-<year>-<month>.md` |
   | Insights from an interview, talk or article (who, when, in which context; per insight what it means for the project) | same | `<name>-interview-insights-<year>-<month>.md` |
   | Solved problem (status active, complete or superseded; question, ground, derivation, challenge, result, next step) | `docs/solve/` | `<date>-<topic>.md` |
   | Decision | `documentation_and_adrs` decides whether it is an ADR (§When to write an ADR) | |

3. **Extend instead of duplicating.** Look for a file on the same subject first. There is one: read it whole, add only
   what it lacks, and correct what the new result overtakes.
4. **Write it so that it is understood without the conversation.** Full sentences and the reasons, not a compressed note;
   these files have no length limit. Only what was worked out: an assumption is marked as one.
5. **Name the sources.** Every research and position file ends with them, with links; for something worked out in the
   conversation the session and its date are the source. A source document needed later is linked where it lies durably
   (`skills/knowledge_processor/write.md` §Durable documents and external assets). Purpose: without its source a later
   reader can neither check nor renew it.
6. **Link and make findable.** Related results name each other, and the project's navigation leads to the file
   (§2.–5. of the skill).
7. **Report** each file with its path, new or extended, and what could not be filed.
