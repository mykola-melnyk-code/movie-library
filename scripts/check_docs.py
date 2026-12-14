#!/usr/bin/env python3
"""Checks the project's documents. Python 3.9 compatible.

  1. relative links in Markdown files point to existing files;
  2. register numbers (D-, Q-, R-, A-) are unique and ascending in each register;
  3. rule numbers (AR-) are unique across docs/rules/ and every rule has Правило, Коли, Перевірка, Джерело;
  4. an active task anchor (docs/tasks/CURRENT.md) has a title, branch, goal, criteria and steps;
  5. after setup (no SETUP.md in the root): no double-brace placeholders left in CLAUDE.md, docs/ and scripts/config.env;
  6. every pair in scripts/shots.list is in the accessibility audit UI test, when that test exists.

Usage: python3 scripts/check_docs.py [--quiet]      exit code 1 on any problem
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness_config  # noqa: E402

ROOT = harness_config.ROOT
sys.path.insert(0, os.path.join(ROOT, ".claude", "hooks"))
problems = []
warnings = []  # printed, but don't fail the check or block a commit


def rel(path):
    return os.path.relpath(path, ROOT)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def outside_fences(text):
    """Yield (line_number, line) for lines outside ``` fenced blocks."""
    fenced = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            yield i, line


def markdown_files():
    patterns = ["*.md", "docs/**/*.md", ".claude/skills/**/*.md", ".claude/agents/*.md"]
    files = set()
    for p in patterns:
        files.update(glob.glob(os.path.join(ROOT, p), recursive=True))
    # Spec Kit's own skills come from `specify init`; their links are Spec Kit's business, not ours.
    return sorted(f for f in files if "/.claude/skills/speckit-" not in f.replace(os.sep, "/"))


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def check_links():
    for path in markdown_files():
        if "/docs/tasks/done/" in path.replace(os.sep, "/"):
            continue  # archived anchors and the old SETUP.md keep their original links
        for n, line in outside_fences(read(path)):
            for target in LINK.findall(re.sub(r"`[^`]*`", "", line)):
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                target = target.split("#", 1)[0]
                target = re.sub(r":\d+$", "", target)
                if not target:
                    continue
                full = os.path.normpath(os.path.join(os.path.dirname(path), target))
                if not os.path.exists(full):
                    problems.append("{}:{}: link to missing {}".format(rel(path), n, target))


def check_register(path, prefixes):
    if not os.path.exists(path):
        problems.append("missing register {}".format(rel(path)))
        return
    seen = {p: [] for p in prefixes}
    for n, line in outside_fences(read(path)):
        if re.match(r"^## [A-Z]+-\d+", line) and not re.match(r"^## [A-Z]+-\d+(?: ·|\.) ", line):
            problems.append("{}:{}: heading format is «## D-NN. Назва» or «## Q-NNN · питання»".format(rel(path), n))
        m = re.match(r"^## ([A-Z]+)-(\d+)(?: ·|\.) ", line)
        if m and m.group(1) in seen:
            seen[m.group(1)].append((int(m.group(2)), n))
    for prefix, items in seen.items():
        numbers = [x for x, _ in items]
        for number, n in items:
            if numbers.count(number) > 1:
                problems.append("{}:{}: duplicate {}-{}".format(rel(path), n, prefix, number))
        for (a, _), (b, n) in zip(items, items[1:]):
            if b <= a:
                problems.append("{}:{}: {}-{} comes after {}-{} (keep ascending)".format(rel(path), n, prefix, b, prefix, a))


def check_rules():
    seen = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "docs", "rules", "*.md"))):
        if os.path.basename(path) == "README.md":
            continue
        blocks = []
        current = None
        for n, line in outside_fences(read(path)):
            m = re.match(r"^## AR-(\d+) · ", line)
            if m:
                current = {"id": int(m.group(1)), "line": n, "text": "", "cancelled": "Скасовано" in line}
                blocks.append(current)
            elif current is not None:
                current["text"] += line + "\n"
        for b in blocks:
            key = b["id"]
            if key in seen:
                problems.append("{}:{}: AR-{:02d} already in {}".format(rel(path), b["line"], key, seen[key]))
            seen[key] = rel(path)
            if b["cancelled"]:
                continue
            for field in ("**Правило.**", "**Коли.**", "**Перевірка.**", "**Джерело.**"):
                if field not in b["text"]:
                    problems.append("{}:{}: AR-{:02d} has no {}".format(rel(path), b["line"], key, field))


def check_anchor():
    try:
        import anchor_lib
    except ImportError:
        problems.append(".claude/hooks/anchor_lib.py is missing")
        return
    a = anchor_lib.read_anchor(ROOT)
    if a is None:
        problems.append("docs/tasks/CURRENT.md is missing (copy docs/tasks/TEMPLATE.md)")
        return
    if not a["active"]:
        return
    where = "docs/tasks/CURRENT.md"
    if not a["title"] or a["title"] in ("немає", "…"):
        problems.append(where + ": active task has no title (# Задача: …)")
    if not a["branch"] or a["branch"] in ("—", "…"):
        problems.append(where + ": active task has no branch")
    if not a["goal"]:
        problems.append(where + ": active task has no goal quote under «## Мета» (AR-01)")
    if not a["criteria"]:
        problems.append(where + ": active task has no criteria under «## Готово, коли» (AR-01)")
    if a["spec"]:
        if a["unit"] == "фаза" and len(a["steps"]) > 7:
            warnings.append("{}/tasks.md: {} phases — propose splitting the feature into two backlog items (AR-06)".format(
                a["spec"], len(a["steps"])))
    elif not a["steps"]:
        problems.append(where + ": active task has no steps under «## Кроки» and no «Специфікація»")
    elif len(a["steps"]) > 7:
        problems.append(where + ": {} steps — split the task (AR-06)".format(len(a["steps"])))


def check_placeholders():
    if os.path.exists(os.path.join(ROOT, "SETUP.md")):
        return
    targets = [os.path.join(ROOT, "CLAUDE.md"), os.path.join(ROOT, "scripts", "config.env")]
    targets += glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True)
    for path in targets:
        if not os.path.exists(path) or "/docs/tasks/done/" in path.replace(os.sep, "/"):
            continue
        for n, line in outside_fences(read(path)):
            if re.search(r"\{\{[A-Z_]+\}\}", line):
                problems.append("{}:{}: placeholder left: {}".format(rel(path), n, line.strip()[:80]))
    config = harness_config.load()
    for key in ("APP_NAME", "PROJECT", "SCHEME", "APP_DIR", "SOURCE_DIRS", "DS_DIR"):
        if not config.get(key):
            problems.append("scripts/config.env: {} is empty".format(key))


def check_audit_sync():
    tests = [t for t in sorted(glob.glob(os.path.join(ROOT, "**", "*UITests", "**", "AccessibilityAuditTests.swift"),
                                         recursive=True))
             if os.sep + "build" + os.sep not in t and "DerivedData" not in t]
    shots = os.path.join(ROOT, "scripts", "shots.list")
    if not tests or not os.path.exists(shots):
        return
    source = read(tests[0])
    for n, line in enumerate(read(shots).splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        screen, scenario = parts[0], (parts[1] if len(parts) > 1 else "default")
        if not re.search(r'\(\s*"{}"\s*,\s*"{}"\s*\)'.format(re.escape(screen), re.escape(scenario)), source):
            problems.append('scripts/shots.list:{}: ("{}", "{}") is not in {} (AR-54)'.format(n, screen, scenario, rel(tests[0])))


def main(argv):
    check_links()
    check_register(os.path.join(ROOT, "docs", "decisions.md"), ["D"])
    check_register(os.path.join(ROOT, "docs", "questions.md"), ["Q"])
    check_rules()
    check_anchor()
    check_placeholders()
    check_audit_sync()
    for w in warnings:
        print("warning: " + w)
    if problems:
        for p in problems:
            print(p)
        print("check_docs: {} problem(s)".format(len(problems)))
        return 1
    if "--quiet" not in argv:
        print("check_docs: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
