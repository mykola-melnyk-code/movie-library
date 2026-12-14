---
name: records
description: Use when recording a decision in docs/decisions.md, an open question in docs/questions.md or an idea in BACKLOG.md, closing or revising one, or when choosing where a choice you made yourself should be written. Covers who may write what, numbering and the entry formats.
---

# Records

The records hold what the project knows and has decided, so no session re-argues settled things or invents facts.
`docs/decisions.md` is public history (D-11): old entries are never rewritten.

| Record | Prefix | File | Who writes it |
|---|---|---|---|
| Decisions | `D-NN` | `docs/decisions.md` | Mykola, with `/decision` or `/plan-change` (user-only commands, D-11); you prepare the one-line summary for him |
| Open questions | `Q-NNN` | `docs/questions.md` | you, whenever a fact is missing (AR-66) |
| Ideas | `I-NNN` | `BACKLOG.md` | `/idea` (you may run it) |
| Session log | — | `docs/worklog/YYYY-MM.md` | `/log` |

`python3 scripts/check_docs.py` checks that `D-` and `Q-` numbers are unique and ascending.

## Your own choices are not decisions

A simple, reversible choice you make yourself (AR-13) does not go into `docs/decisions.md`. Write it where it belongs,
marked «Claude, зворотне за AR-13 (Микола може переглянути)»:
- inside a feature: the feature's `plan.md` or `research.md` (Spec Kit keeps decision, reason, alternatives there);
- otherwise: the anchor's «Журнал».
Anything that changes the product, the constitution, the plan or a past `D-` entry is Mykola's: stop and ask (AR-03).

## Decisions

- When Mykola decides something in the conversation, say so and give him the line to run: `/decision <суть>`. Don't
  write the entry yourself: `/decision` is his command (D-11).
- Format and rules: `.claude/commands/decision.md`. Numbering: `grep -o "^## D-[0-9]*" docs/decisions.md | tail -1`, then
  add one; two digits (`D-15`), three from `D-100`.
- If another branch may have added entries, check it too: `git log --all --oneline -- docs/decisions.md` and
  `git show <branch>:docs/decisions.md | grep "^## D-"`. Take the max across branches.
- **Revising** a decision: a new entry with «**Замінює:** D-XX»; the old entry gets only a last line `→ Змінено в D-NN`.
- A decision that touches the constitution: propose the change with a version bump, never make it without Mykola.
- An answered question becomes a decision; the question gets «закрите → D-NN».

## Questions

- Write one when a fact is missing: a price, a date, a name, Apple's or TMDB's policy, Mykola's preference.
- Priority: 🔴 blocks work now, 🟠 needed before TestFlight, 🟡 some day. Owner: who can answer.
- Where the missing fact sits in a document, write `*(уточнити)*` and the question number.
- Numbering: `grep -o "^## Q-[0-9]*" docs/questions.md | tail -1`, then add one; three digits (`Q-004`).
