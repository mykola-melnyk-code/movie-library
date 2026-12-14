---
name: finish-task
description: Use when the active task in docs/tasks/CURRENT.md is done (all steps ticked, or every task in its tasks.md marked [X]), before saying «готово» and before asking Mykola to merge into main. Runs the checks, the quality councils and the independent review once, updates the records and the backlog, commits everything on the branch, writes the report back to the goal, and after Mykola's word merges with all commits kept and archives the anchor. Not for «де ми?» questions — answer those from the anchor.
---

# Finish a task

A task is finished when Mykola can see, in one message, that the goal he set is met, and the work is merged with his
word. Everything below runs **once**, here; `CLAUDE.md` does not run it separately. Order matters: evidence first, the
report last, nothing left uncommitted before switching to `main`.

**Small change (AR-72):** do §1, then `scripts/check.sh fast`, your own look at a screenshot, the reviewer only if logic
changed, §5–§8.

## 1. Re-read the anchor

Open `docs/tasks/CURRENT.md`, and for a feature its `spec.md` (success criteria, acceptance scenarios) and `tasks.md`.
Every criterion under «Готово, коли» needs evidence; every task in `tasks.md` is `[X]` or explained. List what you have
and what is missing. Missing evidence is work, not a caveat.

## 2. Checks

```bash
scripts/check.sh            # full: docs, ds-lint, format, build, all tests and the accessibility audit
```

All green, output kept for the report (AR-56). If recognition changed, run the reference set too (constitution VI) and
keep the accuracy per level for the log.

## 3. Interface changed? Councils

If anything visible changed, run the `quality-council` skill at the cheapest tier that covers the change and save its
report in `docs/design/councils/`. The full council (tier 3) runs only before a TestFlight build (D-15). Fix and re-run
what failed **at most twice**. If the gate still fails, stop: report the scores in four lines (goal, scores, what
blocks, options) and let Mykola decide (AR-38). If the design system changed, also run `ds-check` in quick mode.

## 4. Independent review

Launch the `reviewer` subagent. Give it: the anchor path, the spec folder (if any), the range `main...HEAD`, the check
output and the council report path. Not your conclusion. It checks every criterion against evidence, the diff against
«Де» and «Поза межами», the constitution and the rules in the anchor, bugs. Fix what it finds or say why not. If you
changed code, re-run `scripts/check.sh`.

## 5. Records and the last commit on the branch

1. With the `records` skill: a decision Mykola made during the task goes to `docs/decisions.md` through `/decision`, which
   he runs: give him the one-line summary to paste. Unknowns become `Q-NNN` in `docs/questions.md`. A rule that caused a
   defect is fixed (AR-16).
2. `BACKLOG.md`: the task's item moves to «✅ Зроблено» with the spec number and today's date. Ideas parked during the
   task stay in «📥 Вхідні ідеї».
3. Tick the criteria in the anchor and add a «Журнал» line «готово до злиття».
4. Commit everything that belongs to the task — council report, records, backlog, anchor, fixes — on the task branch.
5. If `main` moved since the branch started (`git log --oneline HEAD..main` prints something: another task, a journal
   commit), bring it in on the branch: `git merge main`. Journals only grow at the end, so a conflict
   there is resolved by keeping both entries in date order; register numbers: the `records` skill. Then
   `scripts/check.sh fast`.
6. `git status --short` must print nothing. Files that belong to no task: stop and ask Mykola; never carry them to `main`.

## 6. The report back to the goal (AR-05)

Write it in Ukrainian, plain words, in this order:

```
🎯 <назва задачі> · готово до злиття

Мета: «<quote from the anchor>»

✅ <criterion> — <evidence: command, screenshot path, file>
❌ <criterion> — <why, and what is proposed>

Перевірки: check.sh зелений (<short summary>). Ради: Рівень N · UI x,x · Естетика x,x · Зручність x,x → ПРОЙШЛО.
Рецензент: <what it found, what was fixed>.
Нові ідеї за час задачі: <I-NNN from `git diff main...HEAD -- BACKLOG.md`, one line each, or «немає»>.
Стан: закомічено на <branch> (<sha>), у main не злито.
```

Then one question: «Зливаю <branch> у main?».

## 7. Merge and archive in one command (only with Mykola's word in this conversation, AR-21)

All commits of the branch stay in the history (D-15): the worklog points at them, and students browse the project
step by step. `<name>` is the branch name with `/` replaced by `-` (`chore/project-setup` → `chore-project-setup`):
a slash would point `git mv` into a folder that does not exist. Run it as **one** Bash call, so the guard asks Mykola
once:

```bash
test -z "$(git status --short)" && git switch main && git merge --no-ff --no-commit <branch> \
  && git mv docs/tasks/CURRENT.md docs/tasks/done/<YYYY-MM-DD>_<name>.md \
  && cp docs/tasks/TEMPLATE.md docs/tasks/CURRENT.md \
  && sed -i '' 's/^- \*\*Статус:\*\* активна/- **Статус:** завершена, злито <YYYY-MM-DD>/' docs/tasks/done/<YYYY-MM-DD>_<name>.md \
  && git add docs/tasks && git commit -m "<type>(<scope>): <summary> (merge <branch>)" \
  && git branch -d <branch>
```

If any part fails, stop and show the output: never repair `main` by improvising. If the merge stopped half-way, say so
and wait: `git merge --abort` returns `main` to where it was. The merge commit carries the archived anchor; `CURRENT.md`
is back to «немає».

## 8. Next

Report the commit (`git log -1 --oneline`) and the state: «злито в main, не запушено». The agent never pushes
(`.claude/settings.json`); Mykola pushes himself with `git push`. Remind him of `/log` if the session ends here, and ask
which backlog item, if any, becomes the next task.
