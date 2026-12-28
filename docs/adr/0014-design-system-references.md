---
status: accepted
---

# 0014. Keep design system references separate from applicable design languages

Design Atlas provides read-only, offline **Design System References** through the existing CLI’s [systems commands](../../skills/development-workflows/design-atlas/references/systems.md). A brand's public website and its published guidance can address different tasks. A name can also collide with an unrelated entry, as Zendesk Garden does with `theme:garden`.

References have their own identifiers and evidence limits. They may link to a **Design Language Entry** for context. Only the existing catalog supplies entries for application. Preserve the 1.0 catalog, search, routing and write behavior. Named requests and design questions that need guidance can load relevant references on demand.

This decision was accepted on 2026-12-28 for implementation after 1.0.0. The initial scope includes all 30 records in the [reviewed set](https://www.topinspo.design/systems), including source-limited records with explicitly narrower claims.
