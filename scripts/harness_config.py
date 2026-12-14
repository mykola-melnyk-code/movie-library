"""Reads scripts/config.env for the Python scripts. Python 3.9 compatible."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(r"""^\s*([A-Z_][A-Z0-9_]*)=(?:"([^"]*)"|'([^']*)'|([^\s#]*))""")


def load():
    config = {}
    path = os.path.join(ROOT, "scripts", "config.env")
    try:
        with open(path, encoding="utf-8") as f:
            for raw in f:
                m = LINE.match(raw)
                if m:
                    value = next((g for g in m.groups()[1:] if g is not None), "")
                    config[m.group(1)] = value.strip()
    except OSError:
        pass
    return config


def words(value):
    return [w for w in (value or "").split() if w]
