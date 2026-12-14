#!/usr/bin/env python3
"""PreToolUse guard for Bash (rules AR-21, AR-22, AR-67, AR-68, AR-69).

deny — never: force push, --no-verify, deleting Package.resolved, pkill/killall, erasing or deleting simulators,
       rm -rf on broad targets, piping a download into a shell.
ask  — Mykola decides in the permission prompt: commit/merge/rebase on main, push, tag, upload to
       App Store Connect, destructive git resets, installing tools, changing system defaults.
allow on main without asking (AR-21 exception, D-15): a plain `git add <journal paths> && git commit -m …` that
       stages nothing but journals — worklog, devlog, case, BACKLOG.md, plan, decisions, questions.
       (`git push` is also denied outright in .claude/settings.json: Mykola pushes himself.)

Matching runs on the command with quoted strings blanked out, so a commit message that mentions "--no-verify" or
"pkill" is not mistaken for the real thing. Package.resolved is matched on the raw command.
"""
import json
import os
import re
import shlex
import subprocess
import sys

SEP = r"[^;&|\n]*"  # stays inside one command of a chain
GIT = r"\bgit(?:\s+-[Cc]\s+\S+|\s+--[a-z-]+=\S+)*\s+"  # git, optionally with -C <dir> / --git-dir=… before the subcommand


def decide(decision, reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=False))
    sys.exit(0)


def current_branch():
    try:
        result = subprocess.run(
            ["git", "branch", "--show-current"], capture_output=True, text=True, timeout=3,
            cwd=os.environ.get("CLAUDE_PROJECT_DIR") or None,
        )
        return result.stdout.strip()
    except Exception:
        return ""


def blank_quotes(cmd):
    """Replace the contents of '…', "…" and heredoc bodies with spaces, keeping the command's shape."""
    cmd = re.sub(r"<<-?\s*'?(\w+)'?\n.*?\n\1\b", "<<HEREDOC", cmd, flags=re.S)
    cmd = re.sub(r"'[^']*'", "''", cmd)
    cmd = re.sub(r'"(?:[^"\\]|\\.)*"', '""', cmd)
    return cmd


DENY = [
    (GIT + r"push\b" + SEP + r"(\s--force(?!-with-lease)\b|\s-f\b|\s\+\S)",
     "Force push заборонено (AR-67). Якщо гілку треба переписати, спершу спитай Миколу і використай --force-with-lease."),
    (r"\bgit\b" + SEP + r"\s--no-verify\b",
     "--no-verify обходить перевірки (AR-67). Виправ причину, на яку вказує хук."),
    (GIT + r"commit\b" + SEP + r"\s-[a-zA-Z]*n[a-zA-Z]*(\s|$)",
     "git commit -n — це --no-verify (AR-67). Виправ причину, на яку вказує хук."),
    (r"(^|[;&|\s])(pkill|killall)\b",
     "Зупиняй лише свої процеси за PID (AR-22)."),
    (r"\bxcrun\s+simctl\s+(erase|delete)\b|\bxcrun\s+simctl\s+shutdown\s+all\b",
     "Симулятори не стираємо й не видаляємо, усі разом не зупиняємо (AR-22). Зупиняй лише свій за UDID."),
    (r"\brm\s+(-[a-zA-Z]+\s+)*(/|~|~/|\$HOME|\$HOME/|\.|\./|\.\.|\.\./|\*)(\s|$)",
     "rm на корінь, домашню теку, поточну теку чи * заборонено. Назви конкретний шлях."),
    (r"\b(curl|wget)\b[^;&\n]*\|\s*(sudo\s+)?(sh|bash|zsh)\b",
     "Запуск завантаженого скрипта заборонено. Завантаж, прочитай, тоді вирішуй разом із Миколою."),
]
DENY_RAW = [
    (r"\b(rm|git\s+rm)\b" + SEP + r"Package\.resolved",
     "Package.resolved не видаляємо (AR-67): він фіксує версії залежностей."),
]

ASK = [
    (GIT + r"push\b",
     "Пуш — лише на прохання Миколи в цій розмові (AR-68)."),
    (GIT + r"tag\s+(?!-l\b|--list\b)\S",
     "Тег — лише на прохання Миколи (AR-21)."),
    (r"\bxcrun\s+(altool|notarytool)\b|\bxcodebuild\b" + SEP + r"-exportArchive\b|\bfastlane\b",
     "Завантаження збірки в App Store Connect чи TestFlight — лише на прохання Миколи (AR-68)."),
    (GIT + r"reset\s+--hard\b|" + GIT + r"clean\s+-[a-zA-Z]*f|" + GIT + r"branch\s+-D\b|" + GIT + r"checkout\s+--\s|"
     + GIT + r"restore\b(?!" + SEP + r"--staged)",
     "Ця команда відкидає зміни без вороття. Підтверди, що їх справді не треба."),
    (r"\bbrew\s+(install|upgrade|reinstall|tap)\b|\bgem\s+install\b|\bpip3?\s+install\b|\bnpm\s+(i|install)\s+(-g|--global)\b|\bmint\s+install\b",
     "Встановлення інструментів — лише зі згоди Миколи (AR-69)."),
    (r"\bdefaults\s+write\b|(^|[;&|\s])sudo\b",
     "Зміна системних налаштувань — лише зі згоди Миколи."),
]

JOURNALS = ("docs/worklog/", "docs/devlog/", "docs/case/", "BACKLOG.md", "docs/plan.md", "docs/decisions.md",
            "docs/questions.md")


def is_journal(path):
    p = os.path.normpath(path).replace(os.sep, "/")
    return any(p == j.rstrip("/") or (j.endswith("/") and p.startswith(j)) for j in JOURNALS)


def staged_files():
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only"], capture_output=True, text=True, timeout=3,
        cwd=os.environ.get("CLAUDE_PROJECT_DIR") or None,
    )
    return [l.strip() for l in result.stdout.splitlines() if l.strip()]


def journal_only_commit(raw):
    """True for `git add <journal paths> && git commit -m "…"` when nothing but journals ends up staged."""
    if "<<" in raw or "`" in raw or "$" in raw:
        return False
    try:
        lexer = shlex.shlex(raw, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        return False
    commands, current = [], []
    for token in tokens:
        if token in ("&&", ";"):
            if current:
                commands.append(current)
            current = []
        elif token and set(token) <= set("|&<>()"):
            return False
        else:
            current.append(token)
    if current:
        commands.append(current)
    added, committed = [], False
    for c in commands:
        if len(c) < 2 or c[0] != "git":
            return False
        if c[1] == "add":
            if not c[2:] or any(a.startswith("-") or set(a) & set("{}$~`\\[]?*") for a in c[2:]):
                return False  # flags and anything the shell would expand: ask instead
            added += c[2:]
        elif c[1] == "commit" and not committed:
            args, i = c[2:], 0
            while i < len(args):
                if args[i] in ("-m", "--message"):
                    i += 2
                elif args[i] in ("-q", "--quiet") or args[i].startswith("--message="):
                    i += 1
                else:
                    return False
            committed = True
        else:
            return False
    files = staged_files() + added
    return committed and bool(files) and all(is_journal(f) for f in files)


ON_MAIN = GIT + r"(commit|merge|rebase|cherry-pick|revert|am)(?![\w-])"
SWITCH_TO_MAIN = GIT + r"(switch|checkout)\s+(main|master)\b|" + GIT + r"init\b"


def main():
    data = json.load(sys.stdin)
    raw = ((data.get("tool_input") or {}).get("command") or "").strip()
    if not raw:
        return
    cmd = blank_quotes(raw)
    for pattern, reason in DENY_RAW:
        if re.search(pattern, raw):
            decide("deny", reason)
    for pattern, reason in DENY:
        if re.search(pattern, cmd):
            decide("deny", reason)
    branch = current_branch()
    on_main = branch in ("main", "master") or re.search(SWITCH_TO_MAIN, cmd)
    if on_main and re.search(ON_MAIN, cmd):
        if branch in ("main", "master") and journal_only_commit(raw):
            return  # journals go to main without a task (AR-21 exception, D-15)
        decide("ask", "Зміна main — лише зі слова Миколи в цій розмові (AR-21). Журнали можна комітити в main без "
                      "питання, якщо в коміті лише вони: git add <журнали> && git commit -m \"…\".")
    for pattern, reason in ASK:
        if re.search(pattern, cmd):
            decide("ask", reason)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # never block work because the guard itself broke; say so instead
        print(json.dumps({"systemMessage": "guard_bash.py: {}".format(exc)}, ensure_ascii=False))
        sys.exit(0)
