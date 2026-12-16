---
name: Dispatch overview
description: Dispatch operations workbench comparing live outage regions and telemetry baselines.
colors:
  paper: "#f6f4ef"
  ink: "#1d1b18"
typography:
  display:
    fontFamily: Fraunces
  body:
    fontFamily: Public Sans
---

## Overview

The dispatch overview tracks live outage regions alongside a detail table holding period baselines.

## Anti-slop Waivers

- waive DA10 · two active dispatch focal alerts · the dispatch overview compares two live outage regions with distinct severity fills
- waive DA11 · compact live telemetry metric row · the dispatch telemetry header links directly to the detail table holding period baselines
- waive 46a · placeholder benchmark on dispatch tile · the dispatch overview must never fabricate missing quarterly baseline figures
