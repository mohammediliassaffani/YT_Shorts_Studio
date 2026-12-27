# STUDIO_MAP.md (Master Index - Keep Under 100 Lines)

> Read this file first instead of scanning folders. Update it via `/update-memory` after each milestone.

## Folder Map
- `.geminiignore` -> FinOps context guard (excludes `00_SHARED_ASSETS/`, episode media/exports, `.venv/`, binaries)
- `.agents/rules/` -> Active constraints (`01-budget-guard`, `02-windows-ffmpeg`, `03-prompt-standards`, `04-editing-style`)
- `.agents/agents/` -> 7 specialist subagents (indexed below)
- `.agents/skills/` -> 17 installed skills (indexed below)
- `.agents/mcp_config.json` -> Local MCP servers (`ffmpeg`, `yt-dlp`, `youtube-api` disabled)
- `memory-bank/` -> `active_context.md`, `characters_registry.md`, `api_spend_log.json` ($10 active API credit ledger)
- `scripts/yt_shorts_pipeline.py` -> CLI: `new-episode`, `estimate`, `stitch` (`--captions`, `--music`)
- `scripts/generate_refs_api.py` -> Approval-gated Nano Banana 3 API image generator (`--dry-run` default, `--confirm` required, defaults to `04_api_generated/images/`, logs spend)
- `scripts/colab_router.py` -> Approval-gated Colab Pro router: `--type video` (LTX-2.5 A100 -> `04_api_generated/videos/`) and `--type image` (FLUX 3 Image Klein L4 -> `04_api_generated/images/`); `--dry-run` default, `--confirm` required, `--check`, `--shutdown` after batch to save CU
- `publish_checklist.md` & `scripts/check_publish_ready.py` -> 4-platform pre-publish checklist (YT/IG/FB/TikTok) & blocking validator (`a`–`g`, `qa_gate PASS` + `human_approved: true`)
- `00_SHARED_ASSETS/` -> `characters_library/`, `style_references/`, `music/`, `sfx/`, `fonts/`
- `01_EPISODES/` -> One folder per Short (`00_prompts/`, `01_refs/`, `02_raw_clips/`, `02_voice/`, `03_final_export/`, `04_api_generated/{images,videos}/`)

## Specialist Subagents (7 in `.agents/agents/`)
| Agent | Model | Role |
| :--- | :--- | :--- |
| `showrunner` | inherit | Viral English concepts, 0-3s hooks, 30-55s story arcs, series continuity |
| `prompt-director` | inherit | Nano Banana 3 sheets + Omni 1.2 Flash / Flow / LTX-2.5 prompts (Zero-Drift Lock) |
| `montage-engineer` | flash | Windows 11 FFmpeg 9:16 stitching, Whisper captions, audio mixing, HyperFrames ($0) |
| `budget-auditor` | flash | $100 API credit guard, dry-run token/USD estimates, Zero-Waste routing |
| `continuity-bible-keeper` | flash | Character & visual style continuity across episodes (`characters_registry.md`, `00_SHARED_ASSETS/`) |
| `retention-packaging-analyst` | flash | 0-3s hooks, end-to-start loops, Shorts safe zones, high-RPM English & analytics |
| `compliance-policy-auditor` | flash | Pre-publish YPP gatekeeper: originality, GenAI disclosure labels, music carve-outs |

## Installed Skills (17 in `.agents/skills/`)
| Skill | Category | Purpose |
| :--- | :--- | :--- |
| `yt-shorts-director` | Core Studio | Generate full English Short pack, scaffold episode, write `prompt_pack.md` |
| `produce-colab-short` | Core Studio | Universal Short orchestrator: Phase 0 Selector -> L4 FLUX 3 -> A100 LTX-2.5 -> NVENC |
| `montage-short` | Core Studio | Assemble `02_raw_clips/` into 1080x1920 9:16 Short via local FFmpeg ($0) |
| `update-memory` | Core Studio | Refresh `STUDIO_MAP.md`, `active_context.md`, and `characters_registry.md` |
| `viral-youtube-shorts` | Strategy/SEO | Shorts scripts, 0-3s VVSA hooks, flop diagnostics, Creator Pool & RPM math |
| `youtube-seo-optimize` | Strategy/SEO | Browse/Search titles, entity-rich descriptions, tags, chapters, pinned comments |
| `cinematic-video-prompt` | Prompting | Camera angles, movement, lighting, composition & AI video failure fixes |
| `film-crew` | Prompting | Idea-to-shot-list & per-shot prompts (Wan/LTX/Kling/Veo/Runway) + clip diagnosis |
| `ltx-2-5` (`ltx-2-5-prompter`) | Prompting | LTX 2.5 video prompts from ideas or media |
| `ffmpeg-skill` | Local Media ($0) | Modular local FFmpeg CLI suite (cut, join, reframe, captions, loudness, `_contract.py doctor`) |
| `faster-whisper-karaoke-silence-cutter` | Local Media ($0) | Trim >0.35s dead air & burn 9:16 safe-zone ASS karaoke captions locally |
| `ffmpeg-lufs-voiceover-mastering` | Local Media ($0) | Two-pass EBU R128 `-14 LUFS` (-1.0 dBTP) mastering + BGM sidechain ducking |
| `youtube-shorts-originality-firstframe-audit` | Local QA ($0) | 0-3.2s black-frame/silence scan, 4-frame hook strip PNG & metadata strip |
| `hyperframes` | Local Media ($0) | Editable HTML-to-video motion graphics compositions & rendering |
| `sfxmint` | Audio ($0) | Free CC0 sound effects search/fetch by event, set, or description |
| `geminiignore-finops` | FinOps | `.geminiignore` setup & optimization for context/token efficiency |
| `model-handoff` | FinOps | Bounded (<1,500 token) `HANDOFF.md` snapshot for model/session switches |

## Episodes Tracker
| Episode ID | Style | Status | Path |
| :--- | :--- | :--- | :--- |
| `TEST01_three_friends_street` | Realistic/Cinematic | EXPORTED | `01_EPISODES/TEST01_three_friends_street/` |
| `TEST09_diag_english` | realistic | QA_PASSED_DIAGNOSTIC | `01_EPISODES/TEST09_diag_english/` |
| `EP01_the_fee_meeting` | 3d | READY_TO_PUBLISH | `01_EPISODES/EP01_the_fee_meeting/` |
<!-- EPISODE_ROWS_END -->

> Retired episodes: `EP01_penguin_mint_tea` (and `char_penguin_01`) removed in commit `99dc653`.
