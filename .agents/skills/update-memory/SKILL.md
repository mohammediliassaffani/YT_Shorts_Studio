---
name: update-memory
description: Refresh STUDIO_MAP.md, memory-bank/active_context.md, and memory-bank/characters_registry.md at the end of a session to prevent amnesia and save tokens.
---
# /update-memory

Keep the studio's Memory Bank crisp and tiny (< 100 lines per file) so future sessions start fast with minimal tokens.

## Steps
1. Update `memory-bank/active_context.md` with:
   - Current date and active episode ID.
   - Exact stage completed and the single next concrete action.
   - Running total spent from the `$100` API credits.
2. Update `STUDIO_MAP.md` episode status (`IDEA` -> `PROMPTS_READY` -> `REFS_DONE` -> `CLIPS_READY` -> `EXPORTED`).
3. If a new recurring character was created, append a compact entry to `memory-bank/characters_registry.md`.
4. Confirm completion in 3 lines max.