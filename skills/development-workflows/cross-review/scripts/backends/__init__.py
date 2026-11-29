"""Backend registry.

Every module in this package except ``base`` and names starting with ``_`` must expose
``ADAPTER``: an object whose ``record`` dict is the backend's static record. A new backend is
added by dropping one module here; no other file lists adapters. ``backends`` and the docs
generator read the same records through ``records()``.
"""
from __future__ import annotations

import importlib
import pkgutil

INTERNAL = "internal"


def load():
    """Return ``{name: adapter}`` for every registered backend, in name order."""
    found = {}
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda item: item.name):
        if info.name == "base" or info.name.startswith("_"):
            continue
        module = importlib.import_module(f"{__name__}.{info.name}")
        adapter = module.ADAPTER
        name = adapter.record["name"]
        if name in found or name == INTERNAL:
            raise RuntimeError(f"duplicate backend name {name}")
        found[name] = adapter
    return found


def records():
    """Static records only; installation state and CLI versions are probed at runtime."""
    return [adapter.record for adapter in load().values()]


def names():
    """Map every accepted backend name and alias (lower case) to its canonical name."""
    table = {INTERNAL: INTERNAL}
    for name, adapter in load().items():
        table[name] = name
        for alias in adapter.record.get("aliases", ()):
            table[alias.lower()] = name
    return table
