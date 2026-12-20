# Mode Playbook: `review` (Read-Only Default Audit & Bounded Repair)

`review` is **strictly read-only by default**: never silently write files, extract frames without consent, or re-render video during the initial review pass.

## 1. Input-Aware Default Read-Only Inspection

Determine which artifacts the user actually supplied and disclose missing checks honestly as `missing evidence`:

| User-Supplied Input | Default Read-Only Actions | Explicit `missing evidence` Disclosure |
| --- | --- | --- |
| **Source code / script only** | Run `code_video_cli.py audit` (determinism, **Pure-Code Contract**, source/script privacy) and inspect **Beat Sheet** / easing / rig architecture in code | Mark Contact Sheet / rendered visual frame inspection as **`missing evidence`** |
| **Rendered MP4 video or existing Contact Sheet only** | Inspect the existing contact sheet grid directly for proportions, typography, pacing, and privacy leaks. **If only an MP4 was supplied without a contact sheet, ask explicit user consent before extracting contact-sheet frames—never write frames silently.** | Mark static source-code `audit` as **`missing evidence`** |
| **Both source code and Contact Sheet (or approved frames)** | Run `audit` on source **and** visually inspect the Contact Sheet Gate grid end to end | Note only checks not supplied (e.g., live audio sync if silent master) |

Under `no_python_exec`, substitute the explicit `manual checklist only` static review in place of automated `audit` and disclose the missing CLI run honestly.

## 2. Prioritized 5-Star / 4-Star Critique & Mandatory Stop

Group every concrete finding into two priority tiers and **STOP immediately** (zero writes, zero rendering):

- **5-star (must-fix blockers)**: **Pure-Code Contract** breaches, **Deterministic Seek Contract** violations, privacy/host-path/secret leaks, clipped text, broken character proportions, or unreadable contrast.
- **4-star (high-leverage visual upgrades)**: easing curve refinement, beat pacing tightness, camera zoom framing, or visual focal hierarchy polish.

Ask the user which numbered items they want applied (or whether they only want to swap audio).

## 3. Post-Approval Bounded Execution (Only After Explicit User Selection)

- **Targeted visual repairs**: Apply **only** the user-selected items, re-run `audit`, inspect the updated contact sheet, and strictly cap visual repair loops at **at most 2 rounds** (never enter open-ended rewrites).
- **Audio-only swap (BGM or narration)**: When visuals are approved and only the soundtrack or voiceover changes, perform **audio-only remuxing** with FFmpeg stream copy (`ffmpeg -y -i master.mp4 -i new_audio.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest final.mp4`)—**never re-render video frames**.
