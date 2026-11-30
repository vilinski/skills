---
name: ste100
description: Write and review text for people in controlled, simple technical language after ASD-STE100 (Simplified Technical English), with one rule set for English, German and Russian. Use for documentation, a README, a specification, a plan, a report, a commit or PR text, UI text, an error message or a question to a person, and when the user asks for STE, STE100, simplified technical English, einfache Sprache, простой язык, or for simpler, shorter or clearer text. Not for code.
---

# STE100: controlled language for English, German and Russian

ASD-STE100 is a controlled language for English only. This skill applies its rules to English and gives an
adaptation of the same principles for German and Russian. The adaptations are not official standards.

## Files

| File | Content | Read when |
|---|---|---|
| `RULES.md` | The core rules. They apply to all three languages. | Always, first. |
| `references/en.md` | English: the ASD-STE100 rules and limits, word choice, examples. | The reader's language is English. |
| `references/de.md` | German: adaptation, typical faults, examples. | The reader's language is German. |
| `references/ru.md` | Russian: adaptation, typical faults, examples. | The reader's language is Russian. |

## How to use

1. Find the language of the text. Project documentation, project memory and UI text use the language of the
   project, which is English unless the project says otherwise. A conversation uses the language in which the
   person wrote. Do not mix languages in one sentence, except for technical names (commands, file names,
   identifiers, product terms).
2. Read `RULES.md` and the reference of that language (`references/en.md`, `de.md` or `ru.md`).
3. Write the text. Put the most important statement first.
4. Check the text against the list "Check before you send" in `RULES.md`. Correct each fault.

## Strictness

The full specification is very strict. Use one of two levels:

| Level | Use for | What applies |
|---|---|---|
| Full | Procedures, documentation, specifications, UI text, questions to a person | All rules of `RULES.md` and of the language reference |
| Soft ("80 %") | Answers in a conversation, explanations, reports | All rules for sentences and structure. The word rules as far as the subject permits. |

The soft level is the default in a conversation. The user can ask for the full level.

## Scope

- The rules apply to text for people: answers, questions, documents, reports, UI text.
- They do not apply to code, to quoted text, to names, and to text that a tool gives verbatim.
- Technical names stay as they are. Do not translate or simplify a command, an identifier or a fixed term.

## Use in a project

`RULES.md` in the directory of this skill is self-contained. To apply the rules to each text in a project, add
one line to the `AGENTS.md` or `CLAUDE.md` of the project, for example:

> Write text for people after the skill `ste100`: read its `RULES.md` and the reference of the reader's
> language. In a conversation, use the soft level.

Do not copy the rules into the project. One source stays correct.
