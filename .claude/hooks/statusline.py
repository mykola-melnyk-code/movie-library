#!/usr/bin/env python3
"""Status line for Mykola: the active task, its progress, the backlog inbox and the branch.

Examples: 🎯 Каркас застосунку · фаза 2/5 · задачі 7/18 · вхідних ідей 1 · ⎇ 001-app-skeleton
          🎯 Текст кнопки «Додати» · крок 1/1 · ⎇ fix/add-button-copy
Shown by the Claude Code terminal app; the desktop app may not render status lines.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anchor_lib  # noqa: E402


def main():
    root = None
    try:
        data = json.load(sys.stdin)
        root = (data.get("workspace") or {}).get("project_dir") or data.get("cwd")
    except Exception:
        pass
    root = root or anchor_lib.project_root()
    branch = anchor_lib.git_branch(root)
    anchor = anchor_lib.read_anchor(root)
    parts = []
    if anchor and anchor["active"]:
        title = anchor["title"]
        if len(title) > 40:
            title = title[:39] + "…"
        parts.append("🎯 " + title)
        if anchor["steps"]:
            parts.append(anchor_lib.progress_label(anchor) if anchor["current_index"] is not None
                         else "усе виконано → finish-task")
        if anchor["inbox"]:
            parts.append("вхідних ідей {}".format(anchor["inbox"]))
    else:
        parts.append("без активної задачі")
    if branch:
        parts.append("⎇ " + branch)
    print(" · ".join(parts))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("🎯 ?")
