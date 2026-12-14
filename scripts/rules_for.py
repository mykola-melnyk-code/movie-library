#!/usr/bin/env python3
"""Picks the rules (AR-NN) that apply to a task, by the words in their «Коли» line and title.

Usage:
  python3 scripts/rules_for.py "екран список порожній стан"     always-rules in one line + up to 8 closest rules
  python3 scripts/rules_for.py --limit 12 "…"                    more candidates
  python3 scripts/rules_for.py --show AR-29 AR-41                full text of the rules you picked for the anchor
  python3 scripts/rules_for.py --all                             the whole index, one line per rule

Matching compares word stems (the first five letters), so «екрана», «екрани» and «екран» match each other. Words that
fit almost every rule («новий», «зміна», «будь-який») are ignored. Python 3.9 compatible.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORD = re.compile(r"[a-zа-яіїєґ0-9']+", re.IGNORECASE)
STOP = {"або", "для", "щоб", "коли", "якщо", "чи", "що", "як", "на", "та", "і", "й", "в", "у", "з", "the", "and", "for",
        "це", "цей", "ця", "ще", "вже", "все", "усе", "так", "ні"}
STOP_STEMS = ("нови", "нова", "нове", "нові", "будь", "змін", "робо", "зроб", "треба", "потр", "задач")


def stems(text):
    result = set()
    for w in WORD.findall(text.lower()):
        if len(w) < 3 or w in STOP:
            continue
        stem = w[:5]
        if stem.startswith(STOP_STEMS):
            continue
        result.add(stem)
    return result


def load_rules():
    rules = []
    for path in sorted(glob.glob(os.path.join(ROOT, "docs", "rules", "*.md"))):
        if os.path.basename(path) == "README.md":
            continue
        current = None
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        for line in lines:
            m = re.match(r"^## (AR-\d+) · (.+)$", line)
            if m:
                current = {"id": m.group(1), "title": m.group(2), "file": os.path.relpath(path, ROOT),
                           "lines": [line], "when": ""}
                rules.append(current)
                continue
            if current is None:
                continue
            if line.startswith("# "):
                current = None
                continue
            current["lines"].append(line)
            if line.startswith("**Коли.**"):
                current["when"] = line[len("**Коли.**"):].strip()
    return [r for r in rules if "Скасовано" not in r["title"]]


def number(rule):
    return int(rule["id"][3:])


def main(argv):
    rules = load_rules()
    if "--show" in argv:
        wanted = {a.upper() for a in argv if a.upper().startswith("AR-")}
        wanted = {"AR-{:02d}".format(int(w[3:])) for w in wanted if w[3:].isdigit()}
        found = [r for r in rules if r["id"] in wanted]
        for r in sorted(found, key=number):
            print("\n".join(r["lines"]).strip())
            print("— з {}\n".format(r["file"]))
        missing = wanted - {r["id"] for r in found}
        if missing:
            print("Немає таких правил: {}".format(", ".join(sorted(missing))))
        return 0
    if "--all" in argv:
        for r in sorted(rules, key=number):
            print("{:6} {}  ({})".format(r["id"], r["title"], r["file"]))
        return 0

    limit = 8
    if "--limit" in argv:
        i = argv.index("--limit")
        if i + 1 < len(argv) and argv[i + 1].isdigit():
            limit = int(argv[i + 1])
    query = " ".join(a for a in argv if not a.startswith("--") and not a.isdigit())
    wanted = stems(query)
    always = sorted((r for r in rules if r["when"].lower().startswith("завжди")), key=number)
    scored = []
    for r in rules:
        if r in always:
            continue
        score = len(wanted & stems(r["when"] + " " + r["title"]))
        if score:
            scored.append((score, r))
    scored.sort(key=lambda x: (-x[0], number(x[1])))
    print("Завжди: " + ", ".join(r["id"] for r in always) + " (вони вже в CLAUDE.md).")
    if not scored:
        print("Інших збігів немає. Спробуй інші слова або --all.")
        return 0
    print("Найближчі до задачі:")
    for score, r in scored[:limit]:
        print("  {:6} {}  ({})".format(r["id"], r["title"], r["file"]))
    if len(scored) > limit:
        print("  … ще {}; більше: --limit {}".format(len(scored) - limit, len(scored)))
    print("Запиши потрібні в якір і прочитай їх повністю: python3 scripts/rules_for.py --show AR-NN …")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
