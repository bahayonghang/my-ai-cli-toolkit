# Contact Sheet Gate & Decoupled Zero-Credential Audio Contract

## 1. Contact Sheet Gate (Low-Cost Pre-Render Visual QA)

Never jump straight from code to a full high-resolution final render. Always run the **Contact Sheet Gate** inside `scratch_dir` first:

1. **Sample 6–12 key frames**: Include frame `0`, every major beat entrance/midpoint from the **Beat Sheet**, peak motion/camera-zoom moments, every title card, and the final closing frame.
2. **Tile into a single grid image** (e.g., `3x2`, `3x3`, or `4x3` with subtle timestamp labels `t=0.0s` overlaid only on the contact sheet, never baked into final frames).
3. **Inspect five mandatory checks**:
   - **Proportions & rigging**: limbs, cards, aspect ratios, and camera framing stay balanced with no clipping or awkward overlaps.
   - **Typography & contrast**: on-screen copy is readable at target resolution with clean margins and zero truncated strings.
   - **Beat pacing & visual variety**: each sampled beat delivers its declared single `visual_focus` and planned `camera_motion`.
   - **Pure-Code integrity**: no placeholder boxes, broken textures, or unintended static-image pastes.
   - **Privacy & clean stage**: zero leaked OS desktop notifications, browser chrome, personal bookmarks, or host paths (Layer 3 of the Track 3 privacy defense).
4. **Procedural character pose-preview page (Track 1 / `character_rig: true`)**: Pair the contact sheet with a local interactive HTML pose-preview page offering slow-motion scrubbing (`0.1x`–`1.0x`) and pose/gait switching before committing to full 3D rendering.

## 2. Decoupled Zero-Credential Audio Contract

Audio is strictly decoupled from visual frame rendering so changing music, sound effects, or voiceover **never** forces video re-rendering and **never** requires cloud API keys:

| Audio Role | Permitted Zero-Credential Approach | Prohibited |
| --- | --- | --- |
| UI clicks, whooshes, subtle synth beds | Deterministic Web Audio API offline rendering (`OfflineAudioContext`) or local Python/C++ procedural WAV synthesis | Calling cloud music/SFX generation APIs requiring API keys |
| Formal BGM track | User-supplied local audio file (`.wav` / `.mp3` / `.flac`) or local royalty-free asset | Bundling unverified third-party cloud music APIs or credentials |
| Narration / Voiceover | User-supplied recorded track or local already-installed offline TTS on the host machine | Hardcoding unverified or credentialed cloud TTS service names or tokens |

### Audio-Only Remux Command (Zero Video Re-Render)

When the user likes the visuals and only wants to swap BGM or narration, remux with stream copy (`-c:v copy`):

```bash
ffmpeg -y -i master_video.mp4 -i new_audio.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest final_remuxed.mp4
```
