---
name: handoff
description: Use when the context or usage limit is near (~85 %), when a session must stop in the middle of a task, when Mykola pauses a task for another one, or when resuming work another session left or a paused task. Commits what exists on the task branch, updates the anchor and writes a standalone resume note.
---

# Session handoff and pause

Only what is committed and written down survives a limit: the next session sees none of this conversation (AR-24).
The anchor `docs/tasks/CURRENT.md` lives on the task's branch, so switching branches switches tasks: `main` has no active
task, the paused branch keeps its anchor as it was.

## When stopping or pausing

1. **Commit** the work of the task on its branch. Unfinished code: commit message starting `wip:`; it stays in the
   history after the merge, which is fine (D-15). Never commit files of another task. A broken build on the branch is allowed only if
   the note says so.
2. **Update the progress**: feature — tasks `[X]` in `tasks.md`; other tasks — tick steps in the anchor and move
   `← зараз`. Add a «Журнал» line to the anchor with today's date and where you stopped
   («пауза: …» or «ліміт: …»). The status stays «активна»: the task is active on its branch.
3. **Write the note** `docs/handoff/<YYYY-MM-DD>_<task-name>.md` on the same branch:

```markdown
# Передача: <задача>

Гілка: <branch>. Мета: «<цитата з якоря>».

| Що | Коміт | Стан | Наступний крок |
|---|---|---|---|
| <частина> | a1b2c3d | закомічено / у роботі / зламана збірка | <точна дія> |

Незакомічене: нічого (інакше — що і чому).
Рішення Миколи за сесію: «<цитата>» (дата) → D-NN.
Чекає на Миколу: <питання | нічого>.

## Як продовжити
1. `git switch <branch>` і `git log --oneline -5` — останній коміт <sha>.
2. <точна команда чи файл, з якого почати>.
3. Перевірка, що все на місці: `scripts/check.sh fast`.
```

4. **Commit** the anchor and the note on the branch (`docs(handoff): <task>`). If the session ends here, run `/log`
   now, still on the branch: it commits the session entry there. `git status --short` prints nothing.
5. **Pause only:** `git switch main`. The status line now says «без активної задачі», and the next session start lists
   the branch among unmerged branches.
6. Tell Mykola in two lines: where it stopped, the branch name, and the sentence to resume:
   «Перемкнись на гілку <branch>, прочитай docs/handoff/<file> і продовж задачу».

## When resuming

1. `git switch <branch>` (the note and the anchor are on it). Feature: make `.specify/feature.json` (local, not in
   git) point to the anchor's «Специфікація» again, so Spec Kit commands work on this feature.
2. Read the note and the anchor; run the check from «Як продовжити».
3. Compare the branch with the table (the note can be stale: trust `git`, AR-12).
4. Add a «Журнал» line «продовжено <дата>» and continue from the current step. The note stays as history.
