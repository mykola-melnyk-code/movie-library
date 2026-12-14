#!/usr/bin/env python3
"""Keeps the task goal in front of Claude (rules AR-01 … AR-05, AR-71).

  task_anchor.py prompt   — UserPromptSubmit: a short reminder with every message of Mykola's
  task_anchor.py session  — SessionStart (startup, resume, clear, compact): the full anchor and tasks on pause

Reads docs/tasks/CURRENT.md of the checked-out branch (and the specification it names) through anchor_lib. Prints
nothing on a prompt when no task is active.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anchor_lib  # noqa: E402

MAX_CHARS = 1800


def emit(event, text):
    if len(text) > MAX_CHARS:
        text = text[: MAX_CHARS - 1] + "…"
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}, ensure_ascii=False))


def short(text, limit=140):
    return text if len(text) <= limit else text[: limit - 1] + "…"


def step_line(anchor):
    return anchor_lib.progress_label(anchor, with_step_text=True)


def goal_line_hint(anchor):
    unit = anchor["unit"]
    return "🎯 {} · {} N/M".format(anchor["title"], unit)


def paused_line(anchor):
    branches = [b for b in anchor_lib.unmerged_branches() if b != (anchor or {}).get("branch")]
    if not branches:
        return ""
    return "Незлиті гілки (задачі в роботі чи на паузі): {}. Повернутися: git switch <гілка>.".format(", ".join(branches[:6]))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "prompt"
    event = "SessionStart" if mode == "session" else "UserPromptSubmit"
    try:
        sys.stdin.read()
    except Exception:
        pass
    anchor = anchor_lib.read_anchor()
    active = bool(anchor and anchor["active"])

    if mode != "session":
        if not active:
            return
        lines = [
            "🎯 {} · {}".format(anchor["title"], step_line(anchor) or "кроків ще немає"),
            "Мета Миколи: «{}»".format(short(anchor["goal"], 220) or "не записана — заповни CURRENT.md"),
            "Відповідь, що завершує крок чи питає Миколу, почни рядком «{}» (AR-71). "
            "Побічне — /idea у беклог, не виправляй (AR-02); стоп-сигнали — AR-03.".format(goal_line_hint(anchor)),
        ]
        emit(event, "\n".join(lines))
        return

    if not active:
        lines = ["Активної задачі на цій гілці немає (docs/tasks/CURRENT.md). Якщо прохання Миколи змінює код, дизайн, "
                 "специфікацію чи правила, спершу запусти навичку start-task (AR-01). Задачі не потребують: питання, "
                 "пояснення, журнали через команди /log, /idea, /decision, /plan-change і команди вебінарів."]
        paused = paused_line(anchor)
        if paused:
            lines.append(paused)
        emit(event, "\n".join(lines))
        return

    lines = ["🎯 Активна задача: {} (гілка {})".format(anchor["title"], anchor["branch"] or "?")]
    if anchor["spec"]:
        lines.append("Специфікація: {}/ (spec.md, plan.md, tasks.md); .specify/feature.json має вказувати на неї.".format(
            anchor["spec"]))
    lines.append("Мета словами Миколи: «{}»".format(short(anchor["goal"], 400) or "не записана — заповни CURRENT.md"))
    if anchor["criteria"]:
        lines.append("Готово, коли:")
        for c in anchor["criteria"][:6]:
            lines.append("  {} {}".format("✅" if c["done"] else "⬜", short(c["text"])))
    if anchor["where"]:
        lines.append("Де (файли й екрани): " + short(anchor["where"], 200))
    if anchor["out_of_scope"]:
        lines.append("Поза межами: " + "; ".join(short(o, 80) for o in anchor["out_of_scope"][:5]))
    if step_line(anchor):
        lines.append("Зараз " + step_line(anchor) + ".")
    lines.append("У беклозі «📥 Вхідні ідеї»: {}.".format(anchor["inbox"]))
    paused = paused_line(anchor)
    if paused:
        lines.append(paused)
    lines.append("Тримайся мети. Побічне — одним рядком через /idea у BACKLOG.md, не виправляй (AR-02). Третя невдала "
                 "спроба, зміна поза «Де» чи потреба в новому рішенні — зупинись і доповідай у 4 рядки (AR-03). Завершив "
                 "крок — познач його (у tasks.md чи CURRENT.md, AR-04). Відповідь Миколі посеред задачі починай рядком "
                 "«{}» (AR-71).".format(goal_line_hint(anchor)))
    emit(event, "\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # a broken anchor must never block Mykola's message
        print(json.dumps({"systemMessage": "task_anchor.py: {}".format(exc)}, ensure_ascii=False))
        sys.exit(0)
