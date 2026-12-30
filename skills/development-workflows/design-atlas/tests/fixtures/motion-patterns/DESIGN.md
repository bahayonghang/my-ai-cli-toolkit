---
name: Tape desk
description: One recording, four controls. Movement explains a change and then stops.
colors:
  canvas: "#f4f2ec"
  sheet: "#fbfaf6"
  ink: "#24302e"
  quiet: "#55625f"
  line: "#7b8884"
  action: "#1f6455"
  fault: "#9b3324"
---

# Tape desk

## Overview

A transcriber sets playback speed, chooses which notes to show, copies a link and archives the recording. Each row holds one label, one control and its current state. The page is a local example with simulated clipboard and archive events.

## Motion

- The thumb follows the pointer with no easing.
- The segment marker travels for 140ms and never gates the notes.
- The copy label fades for 120ms in a fixed-width cell.
- The hold fill runs for the real 900ms and clears at once on cancel.
- Reduced motion removes all four and keeps the text.

## Colour

Light and dark share the same roles. Action green marks the current value and the main action. Fault red appears with words only.
