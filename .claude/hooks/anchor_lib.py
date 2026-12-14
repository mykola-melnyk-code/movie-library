"""Reads the task anchor (docs/tasks/CURRENT.md), the Spec Kit files it points to and the backlog inbox.

Shared by task_anchor.py (context for Claude), statusline.py (status line for Mykola) and scripts/check_docs.py.
Python 3.9 compatible: macOS ships /usr/bin/python3 3.9 with the Xcode command line tools.

Progress comes from one place only (D-15):
- the anchor names a specification (`- **Специфікація:** specs/NNN-name/`): before tasks.md exists, progress is the
  Spec Kit stage (specification, plan, tasks, implementation); once tasks.md exists, it is the phase of tasks.md
  («## Phase N: …» or «## Фаза N: …») and the count of ticked tasks;
- no specification (a small fix, a chore): progress is the anchor's own «## Кроки».
"""
import os
import re
import subprocess

CHECKBOX = re.compile(r"^\s*-\s*\[([ xX])\]\s*(.*)$")
PHASE = re.compile(r"^##\s+(?:Phase|Фаза)\s+[^:]*:\s*(.*)$", re.IGNORECASE)
EMPTY = ("", "…", "—", "-", "немає")
STAGES = [
    ("spec.md", "специфікація: /speckit-specify, потім /speckit-clarify"),
    ("plan.md", "план: /speckit-plan"),
    ("tasks.md", "задачі: /speckit-tasks"),
    (None, "реалізація: /speckit-implement у новій сесії"),
]


def project_root():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def _sections(text):
    """Split markdown into {heading: [lines]} by '## ' headings. Lines before the first heading go under ''."""
    sections = {"": []}
    current = ""
    in_comment = False
    for line in text.splitlines():
        if not in_comment and "<!--" in line:
            in_comment = "-->" not in line.split("<!--", 1)[1]
            continue
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
            continue
        sections.setdefault(current, []).append(line)
    return sections


def _find(sections, prefix):
    for name, lines in sections.items():
        if name.lower().startswith(prefix.lower()):
            return lines
    return []


def _checkboxes(lines):
    items = []
    for line in lines:
        m = CHECKBOX.match(line)
        if m:
            text = m.group(2).strip()
            items.append({"done": m.group(1).lower() == "x", "text": text, "current": "← зараз" in text})
    return items


def _field(text, name):
    m = re.search(r"^\s*-\s*\*\*" + re.escape(name) + r":\*\*\s*(.+)$", text, re.MULTILINE)
    if not m:
        return ""
    value = re.sub(r"<!--.*?-->", "", m.group(1)).strip().strip("`").strip()
    return "" if value in EMPTY else value


def read_tasks(path):
    """Phases of a Spec Kit tasks.md: {phases: [{text, done, total, ticked}], total, ticked}."""
    text = _read(path)
    if text is None:
        return None
    phases = []
    current = None
    for line in text.splitlines():
        m = PHASE.match(line)
        if m:
            title = re.sub(r"\s*🎯.*$", "", m.group(1)).strip()
            current = {"text": title, "total": 0, "ticked": 0}
            phases.append(current)
            continue
        if line.startswith("## "):
            current = None
            continue
        c = CHECKBOX.match(line)
        if c and current is not None:
            current["total"] += 1
            if c.group(1).lower() == "x":
                current["ticked"] += 1
    for p in phases:
        p["done"] = p["total"] > 0 and p["ticked"] == p["total"]
        p["current"] = False
    return {
        "phases": phases,
        "total": sum(p["total"] for p in phases),
        "ticked": sum(p["ticked"] for p in phases),
    }


def spec_progress(root, spec):
    """Steps for a task that has a specification folder."""
    folder = os.path.join(root, spec)
    tasks = read_tasks(os.path.join(folder, "tasks.md"))
    if tasks and tasks["phases"]:
        return {"unit": "фаза", "steps": tasks["phases"], "tasks_total": tasks["total"], "tasks_ticked": tasks["ticked"]}
    steps = []
    for name, label in STAGES:
        done = bool(name) and os.path.exists(os.path.join(folder, name))
        steps.append({"text": label, "done": done, "current": False})
    return {"unit": "етап", "steps": steps, "tasks_total": 0, "tasks_ticked": 0}


def read_anchor(root=None):
    root = root or project_root()
    text = _read(os.path.join(root, "docs", "tasks", "CURRENT.md"))
    if text is None:
        return None
    title = "немає"
    for line in text.splitlines():
        if line.startswith("# Задача:"):
            title = line.split(":", 1)[1].strip()
            break
    status = _field(text, "Статус")
    sections = _sections(text)
    goal_lines = [l.lstrip("> ").rstrip() for l in _find(sections, "Мета") if l.startswith(">")]
    goal = " ".join(l for l in goal_lines if l and l != "…").strip()
    criteria = [c for c in _checkboxes(_find(sections, "Готово")) if c["text"] not in EMPTY]
    out_of_scope = [l.strip()[2:].strip() for l in _find(sections, "Поза межами") if l.strip().startswith("- ")]
    out_of_scope = [o for o in out_of_scope if o not in EMPTY]
    spec = _field(text, "Специфікація").rstrip("/")
    if spec:
        progress = spec_progress(root, spec)
    else:
        steps = [s for s in _checkboxes(_find(sections, "Кроки")) if s["text"] not in ("…", "1. … ← зараз")]
        progress = {"unit": "крок", "steps": steps, "tasks_total": 0, "tasks_ticked": 0}
    steps = progress["steps"]
    current_index = None
    for i, s in enumerate(steps):
        if s.get("current") and not s["done"]:
            current_index = i
            break
    if current_index is None:
        for i, s in enumerate(steps):
            if not s["done"]:
                current_index = i
                break
    return {
        "title": title,
        "status": status,
        "active": status.lower().startswith("активн"),
        "branch": _field(text, "Гілка"),
        "spec": spec,
        "where": _field(text, "Де"),
        "goal": goal,
        "criteria": criteria,
        "steps": steps,
        "unit": progress["unit"],
        "tasks_total": progress["tasks_total"],
        "tasks_ticked": progress["tasks_ticked"],
        "current_index": current_index,
        "out_of_scope": out_of_scope,
        "inbox": count_inbox(root),
    }


def progress_label(anchor, with_step_text=False, limit=100):
    """«фаза 2/5 · задачі 7/18: Foundational», «етап 2/4: план: /speckit-plan», «крок 1/3: …» or ''."""
    steps = anchor["steps"]
    i = anchor["current_index"]
    if not steps:
        return ""
    if i is None:
        if anchor["unit"] == "фаза":
            return "усі задачі tasks.md відмічені ({}/{}) — час для finish-task".format(
                anchor["tasks_ticked"], anchor["tasks_total"])
        return "усі кроки позначені — час для finish-task"
    label = "{} {}/{}".format(anchor["unit"], i + 1, len(steps))
    if anchor["unit"] == "фаза":
        label += " · задачі {}/{}".format(anchor["tasks_ticked"], anchor["tasks_total"])
    if with_step_text:
        text = clean_step(steps[i]["text"])
        if len(text) > limit:
            text = text[: limit - 1] + "…"
        label += ": " + text
    return label


def count_inbox(root=None):
    """Ideas waiting in BACKLOG.md → «📥 Вхідні ідеї»: where AR-02 parks everything off the goal."""
    text = _read(os.path.join(root or project_root(), "BACKLOG.md"))
    if text is None:
        return 0
    lines = _find(_sections(text), "📥")
    return sum(1 for l in lines if re.match(r"^\s*-\s*\*\*I-\d+", l))


def git_branch(root=None):
    try:
        result = subprocess.run(
            ["git", "branch", "--show-current"],
            capture_output=True, text=True, timeout=3, cwd=root or project_root(),
        )
        return result.stdout.strip()
    except Exception:
        return ""


def unmerged_branches(root=None):
    """Local branches not merged into main: tasks in progress or on pause."""
    try:
        result = subprocess.run(
            ["git", "branch", "--no-merged", "main", "--format=%(refname:short)"],
            capture_output=True, text=True, timeout=3, cwd=root or project_root(),
        )
        return [b.strip() for b in result.stdout.splitlines() if b.strip()]
    except Exception:
        return []


def clean_step(text):
    text = re.sub(r"\s*←\s*зараз\s*$", "", text)
    return re.sub(r"^\d+\.\s*", "", text).strip()
