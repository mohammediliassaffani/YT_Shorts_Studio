# STUDIO_MAP.md (Master Index - Keep Under 100 Lines)

> Read this file first instead of scanning folders. Update it via `/update-memory` after each milestone.

## Folder Map
- `.agents/rules/` -> Active constraints (`01-budget-guard`, `02-windows-ffmpeg`, `03-prompt-standards`, `04-editing-style`)
- `.agents/agents/` -> Specialist subagents (`showrunner`, `prompt-director`, `montage-engineer`, `budget-auditor`)
- `.agents/skills/` -> Slash commands (`/yt-shorts-director`, `/montage-short`, `/update-memory`)
- `memory-bank/` -> `active_context.md`, `characters_registry.md`
- `scripts/yt_shorts_pipeline.py` -> CLI: `new-episode`, `estimate`, `stitch` (`--captions`, `--music`)
- `00_SHARED_ASSETS/` -> `characters_library/`, `style_references/`, `music/`, `sfx/`, `fonts/`
- `01_EPISODES/` -> One folder per Short (`00_prompts/`, `01_refs/`, `02_raw_clips/`, `03_export/`)

## Episodes Tracker
| Episode ID | Style | Status | Path |
| :--- | :--- | :--- | :--- |
| `EP01_penguin_mint_tea` | 3D Animation | PROMPTS_READY | `01_EPISODES/EP01_penguin_mint_tea/` |
<!-- EPISODE_ROWS_END -->