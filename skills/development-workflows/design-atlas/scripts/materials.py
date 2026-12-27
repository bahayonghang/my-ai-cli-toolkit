#!/usr/bin/env python3
"""Read-only desktop glass decision aid. Never probes a host or starts capture."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from design_doc import PROVENANCE_RE


def material_preference(request: dict, contract: str | None) -> str:
    """Selection is an explicit choice. No prompt or catalog hit authorizes capture."""
    selection = request["selection"]
    if selection != "auto":
        return selection
    if contract == "style:airy-glass":
        return "synthetic"
    if contract and contract != "style:native-glass":
        return "preserve"
    return "system"


def capture_blocker(host: dict) -> str | None:
    """This reports observed capability, never a request to start or retry capture."""
    if host["stack"] not in {"gpui", "tauri"} or "hyperglass" not in host["materials"]:
        return "unsupported"
    if host["mount"] != "verified":
        return "mount"
    if host["capture_result"] == "revoked":
        return "revoked"
    if host["capture_permission"] is not True:
        return "permission"
    if host["capture_result"] != "ok":
        return "capture-failed"
    return None


def resolve_material(preference: str, host: dict, settings: dict) -> dict:
    """Re-evaluate a single surface from current host facts without rewriting preferences."""
    ground = "black" if settings["oled"] else "theme"

    def state(effective: str, reason: str | None = None) -> dict:
        return {"preference": preference, "effective": effective, "reason": reason,
                "capture": effective == "hyperglass", "ground": ground}

    if settings["high_contrast"]:
        if not (settings["oled"] and host["contrast_black"]):
            ground = "contrast"
        return state("solid", "high-contrast")
    for switch in ("system_reduce", "app_reduce", "oled"):
        if settings[switch]:
            return state("solid", switch.replace("_", "-"))
    if preference in {"solid", "preserve"}:
        return state(preference)
    if host["os"] == "linux":
        return state("solid", "linux")
    if host["stack"] in {"web", "tauri-webview"}:
        if preference == "synthetic":
            return state("synthetic")
        if preference != "web-filter":
            return state("solid", "host-only")
        if "web-filter" not in host["materials"]:
            return state("solid", "unsupported")
        return state("web-filter")
    version = host["version"]
    windows = host["os"] == "windows"
    if not version:
        return state("solid", "unknown-version")
    legacy = windows and version < 22621
    if legacy and host["surface"] != "main":
        return state("solid", "legacy-auxiliary")
    if preference == "synthetic":
        return state("synthetic")

    reason = None
    if windows and host["stack"] in {"gpui", "tauri", "nsh"}:
        if preference == "hyperglass":
            reason = capture_blocker(host)
            if not reason:
                return state("hyperglass")
        if legacy and preference != "acrylic":
            return state("solid", reason or "legacy")
        if preference == "system" and host["surface"] == "popup":
            return state("solid", "popup")
        surface = "mica" if preference in {"system", "hyperglass"} else preference
        if surface not in {"mica", "mica_alt", "acrylic"}:
            return state("solid", "unsupported")
    elif host["os"] == "macos" and version >= 13:
        if preference == "hyperglass":
            reason = "unsupported"
        liquid = version >= 26 and "liquid_glass" in host["materials"]
        surface = "liquid_glass" if liquid and preference != "vibrancy" else "vibrancy"
        if preference not in {"system", "hyperglass", surface}:
            reason = "unsupported"
    else:
        return state("solid", "unsupported")
    if surface not in host["materials"]:
        return state("solid", reason or "unsupported")
    if host["backdrop_ok"] is not True:
        return state("solid", "backdrop-failed")
    return state(surface, reason)


def main() -> None:
    example = 'Pass one JSON object on stdin. For a preference only, use {"request":{"selection":"auto"}}'
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=example + ". See references/desktop-materials.md for host and settings inputs.",
    )
    parser.add_argument("--design", type=Path, help="read existing DESIGN.md provenance")
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin)
        if not isinstance(data, dict):
            raise ValueError("expected one JSON object")
        contract = data.get("contract")
        if args.design:
            match = PROVENANCE_RE.search(args.design.read_text(encoding="utf-8"))
            contract = match.group(1) if match else "custom"
        preference = material_preference(data["request"], contract)
        if "host" in data:
            print(json.dumps(resolve_material(preference, data["host"], data["settings"])))
        else:
            print(json.dumps({"preference": preference}))
    except (ValueError, TypeError, KeyError, OSError) as error:
        parser.error(f"{error}. {example}")


if __name__ == "__main__":
    main()
