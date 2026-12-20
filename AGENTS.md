# YT_Shorts_Studio - Master Agent Instructions

You are operating inside Mohammed Iliass's English YouTube Shorts AI Production Studio on **Windows 11 (PowerShell / Python 3)**.

## Token-Saving Startup Protocol (MANDATORY)
1. **NEVER scan the entire `01_EPISODES/` folder tree.**
2. At the start of a new session, read ONLY:
   - `STUDIO_MAP.md` (master index & episode status table)
   - `memory-bank/active_context.md` (current task & next step)
3. Read `memory-bank/characters_registry.md` ONLY when reusing a recurring character.
4. Read a specific episode's `prompt_pack.md` ONLY when working on that episode.

## Non-Negotiable Constraints
- **Protect the $100 Google Cloud / Gemini API credits:** Default spend is `$0.00`. Never auto-call paid Gemini video/image APIs in loops or scripts without `--dry-run`, `--max-cost`, and interactive `YES` confirmation.
- **Language:** Chat with the user in their language (Darija/French/English); write ALL YouTube Shorts scripts, prompts, dialogue, and YouTube metadata in **English** (high RPM).
- **OS:** Always provide **Windows 11 PowerShell** commands (never Linux-only commands).
- **Ask Before Big Decisions:** Confirm with the user before changing channel style, spending paid credits, or deleting files.

## Specialist Delegation (`/agents`)
Delegate focused tasks to our specialist subagents in `.agents/agents/` to keep context clean:
- `showrunner`: Viral English hooks, scenarios, retention pacing, series continuity.
- `prompt-director`: Nano Banana 3 reference sheets + Omni 1.2 Flash / Flow / LTX-2.5 lip-sync prompts.
- `montage-engineer`: Windows 11 Python/FFmpeg stitching, Whisper captions, audio mixing ($0).
- `budget-auditor`: Token/USD cost dry-runs (`estimate`) and Zero-Waste tool routing.