---
name: start-task
description: Use before changing any code, design, specification or rule in this project when docs/tasks/CURRENT.md has no active task, when Mykola asks for something new (a backlog item, a feature, a fix), before the first Spec Kit command of a new feature, or when he asks to switch tasks. Writes the task anchor (goal in Mykola's words, done criteria, where, out of scope, the specification folder or steps, budget), picks the rules and creates the branch. Has a light path for small changes. Not needed for journal commands (/log, /idea, /decision, /plan-change, webinar commands).
---

# Start a task

The anchor in `docs/tasks/CURRENT.md` keeps a long task from drifting (rules AR-01 … AR-06, AR-71). Hooks show it to
you with every message and after compaction; the status line and the «🎯» line of your replies show it to Mykola.
Spec Kit says **what** gets built (spec, plan, tasks); the anchor keeps **why** in front of everyone and gives the
progress (D-15). Write it so that, at the end, Mykola recognises his own words and can tick each criterion.

## 1. One task at a time

Read `docs/tasks/CURRENT.md` (it belongs to the checked-out branch).
- No active task (`Статус: немає`): go on.
- An active task exists and the new request is part of its goal: no new task.
- An active task exists and the request is something else: tell Mykola in two lines (the active goal, where it stands)
  and offer: finish it first, put the new request in the backlog with `/idea`, or pause the active one with the
  `handoff` skill (its anchor stays on its branch) and start the new one from `main`. Do what he picks.

## 2. Which path

| Path | When | Branch | Progress |
|---|---|---|---|
| **Small change** (AR-72) | one step, at most three files, no new screen, no new decision: a label, a token value, a rename, a small bug | `fix/…`, `chore/…`, `docs/…` | one step in the anchor |
| **Feature** (constitution, D-11) | new functionality, usually a `BACKLOG.md` item | `NNN-short-name`, same as the spec folder | Spec Kit stages, then the phases of `tasks.md` |
| **Service task** | refactoring, tooling, docs, a design-system change without a new feature | `chore/…`, `refactor/…`, `docs/…` | up to 7 steps in the anchor |

Small change: write a short anchor (title, goal quote, one criterion, «Де», one step), create the branch (§6), do it,
then `finish-task` (its small-change path). Skip §3–§5.

## 3. Goal in Mykola's words

Copy his request verbatim as a quote. For a backlog item, also note its number (`Беклог: I-012`). If the goal is
unclear, ask **one** question that would change what gets built, with your recommended answer. Don't ask what `docs/`
already answers (AR-14): read `docs/context/product-brief.md`, `docs/decisions.md` and the constitution first.

## 4. Criteria, where, out of scope, size

- **Done when:** 2–5 criteria a person can check by looking: a screen state, a command result, a file.
  «На iPhone SE з великим шрифтом назва фільму видна повністю», not «покращено UX».
  For a feature, start with the goal-level criteria plus «специфікацію погоджено Миколою»; after `/speckit-specify` and
  `/speckit-clarify`, copy the spec's success criteria (`SC-NNN`) here in short.
- **Де:** the files, folders and screens the task will change. For a feature: the spec folder and the screens or areas
  named in the request; refine it from `plan.md`. A change outside «Де» is a stop signal (AR-03).
- **Out of scope:** what this task deliberately won't touch. This is where future «заодно» go.
- **Size:** a service task has at most 7 steps (AR-06). A feature whose `tasks.md` has more than 7 phases is too big:
  propose splitting it into two backlog items. The first visible result comes early (AR-07).
- **Budget:** default «до 3 спроб на одну проблему; кожну невдалу спробу — рядком у «Журнал»». Tighten it for risky work.
- **Screen brief** (only for a screen, card, row or sheet, AR-25): role and moment, the one question the screen
  answers, fields P1/P2/P3.

## 5. Rules

The constitution (`.specify/memory/constitution.md`) applies to every task. Then run
`python3 scripts/rules_for.py "<key words of the task>"`. It lists the always-rules in one line and the closest others.
Pick the ones that apply, write their numbers under «Правила», and read only those in full:
`python3 scripts/rules_for.py --show AR-29 AR-41`.

## 6. Branch

Feature: the spec folder and the branch share one name, `NNN-short-name`. `NNN` is the next number after the highest
folder in `specs/`, three digits (`001`, `002`); the short name is 2–4 English words in kebab case.

```bash
git status --short            # must be empty; never carry another task's changes
git switch main
git switch -c <NNN-short-name | fix/… | chore/… | docs/…>
```

If `main` has uncommitted changes that are not journals, stop and ask.

## 7. Write the anchor

Copy `docs/tasks/TEMPLATE.md` to `docs/tasks/CURRENT.md` and fill every section. `Статус: активна`, `Почато:` today's
date (YYYY-MM-DD). Feature: `Специфікація: specs/NNN-short-name/`, delete «Кроки». Other paths: mark the first step
`← зараз`, `Специфікація: —`. Delete the screen brief when it does not apply. Run `python3 scripts/check_docs.py` (it
checks the anchor is complete). Commit the anchor on the branch (`docs(tasks): start <name>`).

## 8. Show Mykola

Five lines at most: the goal quote, the criteria, «Де», what is out of scope, the branch. If the session keeps an app
task list, its intro line starts with the goal.
- Feature: end with the next Spec Kit command for this task, e.g. `/speckit-specify <one sentence from the goal>`. Run it
  yourself only when Mykola asked you to go on.
- The criteria are his words, or the task is one or two steps: start without waiting.
- The criteria are your interpretation of a bigger task: end with «Так?» and wait for his «так» or corrections. The
  final report is checked against these criteria, so they must be his.

## Spec Kit inside the task

- **After `/speckit-specify`:** check the folder it created. If its name differs from the anchor, the folder wins: fix
  «Специфікація» and rename the branch before the next commit (`git branch -m <folder-name>`). Check that
  `.specify/feature.json` points to this folder. It is local (in `.gitignore`): when you resume a paused feature, point
  it back.
- **After `/speckit-tasks`:** in `BACKLOG.md`, add `→ specs/NNN-…` to the task's item. An item from «📥 Вхідні» or
  «🔍 Розглянуто» moves to «📐 Специфіковано»; an item already in «🗓 Заплановано» stays there with the link.
- **Specification and implementation run in different sessions** (`docs/agent-guide.md`): `/speckit-specify` →
  `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` in one, then a new session for `/speckit-implement`. The
  anchor lives on the branch, so the new session sees it at start.
- Specifications here are written in Ukrainian (D-11). Keep the Spec Kit headings («## Phase N: …»): the hook counts
  progress by them.

## During the task

- Every reply that finishes a step or asks Mykola something starts with the line the hook shows, e.g.
  `🎯 <назва задачі> · фаза 2/5` or `🎯 <назва задачі> · крок 1/3` (AR-71).
- Finished a step → feature: tick its tasks `[X]` in `tasks.md`; other paths: tick the step in the anchor and move
  `← зараз`. Commit on the branch (AR-04, AR-18).
- A failed attempt → a «Журнал» line «спроба N: …». The third → stop signal (AR-03).
- Noticed something outside the goal → `/idea` (one backlog line), don't fix it (AR-02).
- «Де ми?» → answer from the anchor and the hook's progress line: goal, stage or phase, done, ideas waiting. No checks,
  no reviewer.
- Ending the task → skill `finish-task`.
