#!/usr/bin/env python3
"""Finds raw design values outside the design-system folder (rules AR-42, AR-48).

Usage:
  python3 scripts/ds_lint.py              every Swift file in SOURCE_DIRS, except DS_DIR and test folders
  python3 scripts/ds_lint.py --summary    counts by rule and by file (for ds-check)
  python3 scripts/ds_lint.py --staged     only Swift files staged for commit (git pre-commit hook)
  python3 scripts/ds_lint.py <file> …     only these files

Allowed outside the design system: DS tokens and components, system hierarchical styles (.primary, .secondary),
.padding() without a number, spacing: 0. To keep one line on purpose, add `// ds-lint: ignore <reason>` on the same
line or the line above. Exit code 1 when anything is found. Python 3.9 compatible.
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness_config  # noqa: E402

NAMED = r"(red|orange|yellow|green|mint|teal|cyan|blue|indigo|purple|pink|brown|gray|grey|black|white)"
RULES = [
    ("colour", re.compile(r"\b(UI)?Color\s*\(\s*(red|hue|white|\.sRGB|\.displayP3|hex)\s*[:,)]"),
     "сирий колір → DS.Color.<роль>"),
    ("colour", re.compile(r"#colorLiteral\("), "сирий колір → DS.Color.<роль>"),
    ("colour", re.compile(r"\bColor\.\s*" + NAMED + r"\b"), "іменований колір → DS.Color.<роль>"),
    ("colour", re.compile(r"\b(foregroundStyle|foregroundColor|tint|background|fill|stroke|accentColor|border)\(\s*\."
                          + NAMED + r"\b"), "іменований колір → DS.Color.<роль>"),
    ("colour", re.compile(r"\bColor\(\s*\""), "колір за назвою з каталогу → DS.Color.<роль>"),
    ("font", re.compile(r"\.system\(\s*size\s*:"), "фіксований розмір шрифту → DS.Font.<стиль>"),
    ("font", re.compile(r"\b(Font\.custom|\.custom)\(\s*\""), "власний шрифт поза дизайн-системою → DS.Font.<стиль>"),
    ("spacing", re.compile(r"\.padding\(\s*(\.[A-Za-z]+\s*,\s*|\[[^\]]*\]\s*,\s*)?-?\d+(\.\d+)?\s*\)"),
     "число у відступі → DS.Space.<крок>"),
    ("spacing", re.compile(r"\bspacing\s*:\s*[1-9]\d*(\.\d+)?\b"), "число в spacing → DS.Space.<крок>"),
    ("radius", re.compile(r"(cornerRadius\s*:\s*|\.cornerRadius\(\s*)\d+(\.\d+)?"), "число в радіусі → DS.Radius.<роль>"),
    ("motion", re.compile(r"\.(easeIn|easeOut|easeInOut|linear|spring|snappy|bouncy|smooth|interpolatingSpring|timingCurve)"
                          r"\([^)]*?\b(duration|response)\s*:\s*\d"), "тривалість анімації → DS.Motion.<роль>"),
]
IGNORE = "ds-lint: ignore"


def git_lines(args):
    result = subprocess.run(["git"] + args, capture_output=True, text=True, cwd=harness_config.ROOT)
    return [l for l in result.stdout.splitlines() if l.strip()]


def is_test_path(rel):
    return any(part.endswith("Tests") or part == "Tests" for part in rel.split(os.sep))


def collect(config, argv):
    ds_dir = os.path.normpath(config.get("DS_DIR", "")) if config.get("DS_DIR") else None
    if "--staged" in argv:
        files = [f for f in git_lines(["diff", "--cached", "--name-only", "--diff-filter=ACMR"]) if f.endswith(".swift")]
    else:
        explicit = [a for a in argv if not a.startswith("--")]
        if explicit:
            files = explicit
        else:
            files = []
            for base in harness_config.words(config.get("SOURCE_DIRS", "")):
                for dirpath, _, names in os.walk(os.path.join(harness_config.ROOT, base)):
                    for name in names:
                        if name.endswith(".swift"):
                            files.append(os.path.relpath(os.path.join(dirpath, name), harness_config.ROOT))
    result = []
    for f in files:
        rel = os.path.normpath(os.path.relpath(os.path.join(harness_config.ROOT, f), harness_config.ROOT))
        if ds_dir and (rel == ds_dir or rel.startswith(ds_dir + os.sep)):
            continue
        if is_test_path(rel):
            continue
        result.append(rel)
    return sorted(set(result))


def scan(rel):
    findings = []
    try:
        with open(os.path.join(harness_config.ROOT, rel), encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return findings
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(("//", "*", "/*")):
            continue
        if IGNORE in line or (i > 0 and IGNORE in lines[i - 1]):
            continue
        code = line if '"' in line else line.split("//", 1)[0]  # keep strings intact; drop trailing comments
        for rule, pattern, hint in RULES:
            if pattern.search(code):
                findings.append((rel, i + 1, rule, hint, stripped))
                break
    return findings


def main(argv):
    config = harness_config.load()
    if not config.get("DS_DIR") or not config.get("SOURCE_DIRS"):
        print("ds_lint: DS_DIR or SOURCE_DIRS is empty in scripts/config.env — nothing checked (SETUP.md, step 4)")
        return 0
    findings = []
    for rel in collect(config, argv):
        findings.extend(scan(rel))
    if not findings:
        return 0
    if "--summary" in argv:
        by_rule, by_file = {}, {}
        for rel, _, rule, _, _ in findings:
            by_rule[rule] = by_rule.get(rule, 0) + 1
            by_file[rel] = by_file.get(rel, 0) + 1
        print("ds_lint: {} raw values outside {}".format(len(findings), config["DS_DIR"]))
        for rule, n in sorted(by_rule.items(), key=lambda x: -x[1]):
            print("  {:8} {}".format(rule, n))
        print("by file:")
        for rel, n in sorted(by_file.items(), key=lambda x: -x[1]):
            print("  {:4} {}".format(n, rel))
    else:
        for rel, line_no, rule, hint, text in findings:
            print("{}:{}: [{}] {}\n    {}".format(rel, line_no, rule, hint, text))
        print("ds_lint: {} raw values outside {} (AR-42). Use tokens, or `// ds-lint: ignore <reason>`."
              .format(len(findings), config["DS_DIR"]))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
