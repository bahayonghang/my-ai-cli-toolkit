#!/usr/bin/env python3
"""Read-only desktop glass decision aid. Never probes a host or starts capture."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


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


def check_choice(field: str, value: object, choices: tuple[str, ...]) -> None:
    if value not in choices:
        raise ValueError(f"{field} must be one of {', '.join(choices)}")


def validate_surface(host: dict, settings: dict) -> None:
    if not isinstance(host, dict) or not isinstance(settings, dict):
        raise ValueError("host and settings must be supplied together as objects")
    check_choice("host.stack", host.get("stack"), ("gpui", "tauri", "tauri-webview", "web", "appkit", "nsh"))
    check_choice("host.os", host.get("os"), ("windows", "macos", "linux"))
    check_choice("host.surface", host.get("surface"), ("main", "popup", "secondary"))
    check_choice("host.mount", host.get("mount"), ("none", "same-hwnd", "verified"))
    check_choice("host.capture_result", host.get("capture_result"), ("inactive", "ok", "failed", "revoked"))
    version = host.get("version")
    if "version" not in host or (version is not None and (type(version) is not int or version <= 0)):
        raise ValueError("host.version must be a positive integer or null")
    materials = host.get("materials")
    if not isinstance(materials, list) or not all(isinstance(name, str) and name.strip() for name in materials):
        raise ValueError("host.materials must be an array of nonempty material names")
    for key in ("backdrop_ok", "capture_permission", "contrast_black"):
        if not isinstance(host.get(key), bool):
            raise ValueError(f"host.{key} must be a boolean")
    for key in ("high_contrast", "system_reduce", "app_reduce", "oled", "reduce_motion"):
        if not isinstance(settings.get(key), bool):
            raise ValueError(f"settings.{key} must be a boolean")


def main() -> None:
    example = 'Pass one JSON object on stdin. For a preference only, use {"request":{"selection":"auto"}}'
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=example + ". See references/desktop-materials.md for host and settings inputs.",
    )
    parser.add_argument("--design", type=Path, help="read existing DESIGN.md provenance")
    args = parser.parse_args()
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("expected one JSON object")
        request = data.get("request")
        if not isinstance(request, dict):
            raise ValueError("request must be an object")
        check_choice("request.selection", request.get("selection"), (
            "auto", "system", "synthetic", "solid", "mica", "mica_alt", "acrylic",
            "hyperglass", "liquid_glass", "vibrancy", "web-filter",
        ))
        if "prompt" in request and not isinstance(request["prompt"], str):
            raise ValueError("request.prompt must be a string")
        contract = data.get("contract")
        if contract is not None and (not isinstance(contract, str) or not contract.strip()):
            raise ValueError("contract must be a nonempty string or null")
        if args.design:
            from design_doc import verified_catalog_entry_id

            contract = verified_catalog_entry_id(args.design.read_text(encoding="utf-8-sig")) or "custom"
        preference = material_preference(request, contract)
        if "host" in data or "settings" in data:
            validate_surface(data.get("host"), data.get("settings"))
            print(json.dumps(resolve_material(preference, data["host"], data["settings"])))
        else:
            print(json.dumps({"preference": preference}))
    except (ValueError, TypeError, KeyError, OSError) as error:
        parser.error(f"{error}. {example}")


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
