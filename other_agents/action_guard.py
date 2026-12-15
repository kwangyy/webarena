"""Run the agents' pyautogui code, and nothing else.

All three agents turn the model's chosen action into a string of Python
(``import pyautogui; pyautogui.click(812, 344, clicks=1, button='left')``),
which their own OSWorld loops pass to ``exec``. Here that code runs on the
server that also reaches the WebArena sites, so it is checked first: only
mouse, keyboard and clipboard calls, ``time.sleep`` and plain values are
allowed. Anything else (``subprocess``, ``requests``, file access) is refused
and the step is recorded as blocked. That keeps a run to what a person at the
screen could do, as WebArena intends, and the server safe from a model's code.
"""
from __future__ import annotations

import ast
import builtins
import re
from typing import Any

ALLOWED_CALLS = {
    "pyautogui": {
        "click", "doubleClick", "tripleClick", "rightClick", "middleClick", "leftClick",
        "moveTo", "moveRel", "move", "dragTo", "dragRel", "drag", "mouseDown", "mouseUp",
        "scroll", "vscroll", "hscroll", "write", "typewrite", "press", "keyDown", "keyUp", "hotkey",
        "position", "size", "sleep",
    },
    "time": {"sleep"},
    "pyperclip": {"copy", "paste"},
}
MODULES = set(ALLOWED_CALLS)
SAFE_BUILTINS = {"range", "len", "int", "float", "str", "min", "max", "abs", "round", "list", "tuple",
                 "True", "False", "None"}
_ALLOWED_NODES = (
    ast.Module, ast.Expr, ast.Call, ast.Name, ast.Load, ast.Store, ast.Constant, ast.Attribute, ast.keyword,
    ast.Import, ast.alias, ast.Assign, ast.Tuple, ast.List, ast.UnaryOp, ast.USub, ast.UAdd, ast.BinOp,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.For, ast.Pass, ast.JoinedStr,
    ast.FormattedValue,
)
# Setup steps the agents put in front of type() for their OSWorld VMs, cut before the check: the server has
# what they install (pyperclip in every agent venv, xclip and xsel from apt; other_agents/README.md).
# Agent S3 / VLAA-GUI: install pyperclip with sudo/pip when it is missing.
_PYPERCLIP_INSTALL = re.compile(r"\ntry:\n    import pyperclip\nexcept ImportError:\n(?:    [^\n]*\n|\n)*")
# OS-Symphony: `sudo apt-get install -y xclip xsel` (through any proxy) before every type(), after
# `import os;import subprocess;`, which serve only that step.
_XCLIP_INSTALL = re.compile(r"p_http = os\.environ\.get\('http_proxy'\).*?apt-get install -y xclip xsel', "
                            r"shell=True, check=True\);", re.S)
_SETUP_IMPORTS = re.compile(r"\bimport (?:os|subprocess);")


class BlockedAction(Exception):
    """The code does something other than mouse, keyboard and clipboard actions."""


def normalize(code: str) -> str:
    """``code`` without the agents' known VM setup steps (see above); everything else is left to check()."""
    code = _PYPERCLIP_INSTALL.sub("\nimport pyperclip\n", code)
    if _XCLIP_INSTALL.search(code):
        code = _SETUP_IMPORTS.sub("", _XCLIP_INSTALL.sub("", code))
    return code


def check(code: str) -> ast.Module:
    """Parse ``code`` and raise BlockedAction unless it only uses the allowed calls."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise BlockedAction(f"not valid Python: {exc.msg}") from None
    assigned = {t.id for node in ast.walk(tree) if isinstance(node, (ast.Assign, ast.For))
                for t in ast.walk(node.targets[0] if isinstance(node, ast.Assign) else node.target)
                if isinstance(t, ast.Name)}
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise BlockedAction(f"{type(node).__name__} is not allowed")
        if isinstance(node, ast.Import):
            bad = [a.name for a in node.names if a.name not in MODULES or (a.asname and a.asname != a.name)]
            if bad:
                raise BlockedAction(f"import of {', '.join(bad)} is not allowed")
        elif isinstance(node, ast.Attribute):
            if not (isinstance(node.value, ast.Name) and node.value.id in MODULES
                    and node.attr in ALLOWED_CALLS[node.value.id]):
                raise BlockedAction(f"{ast.unparse(node)} is not allowed")
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id not in SAFE_BUILTINS:
                raise BlockedAction(f"call to {func.id} is not allowed")
            if not isinstance(func, (ast.Name, ast.Attribute)):
                raise BlockedAction("only direct calls are allowed")
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id not in MODULES and node.id not in SAFE_BUILTINS and node.id not in assigned:
                raise BlockedAction(f"name {node.id} is not allowed")
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if not all(isinstance(t, (ast.Name, ast.Tuple, ast.List, ast.Store)) for t in ast.walk(target)):
                    raise BlockedAction("only assignments to plain names are allowed")
                if any(isinstance(t, ast.Name) and t.id in MODULES for t in ast.walk(target)):
                    raise BlockedAction("a module name cannot be reassigned")
    return tree


def _import_allowed(name: str, *args: Any, **kwargs: Any):
    if name not in MODULES:
        raise ImportError(f"import of {name} is not allowed")
    return builtins.__import__(name, *args, **kwargs)


def run(code: str, modules: dict[str, Any]) -> None:
    """Check ``code``, then run it with only the allowed modules and builtins in reach.

    ``modules`` maps "pyautogui", "time", "pyperclip" to the imported modules
    (some agents' code uses them without importing them first).
    """
    tree = check(code)
    safe = {name: getattr(builtins, name) for name in SAFE_BUILTINS if hasattr(builtins, name)}
    safe["__import__"] = _import_allowed
    exec(compile(tree, "<agent action>", "exec"), {"__builtins__": safe, **modules})  # noqa: S102 - checked above
