# YT_Shorts_Studio: Video Workflow Inventory

- **Generated:** 2026-12-21 (read-only audit; no code or config was changed)
- **Inspected:** every project file in `C:\YT_Shorts_Studio` (excluding `.venv/`, `.git/` internals), the Google Drive bridge `G:\My Drive\YT_Shorts_Bridge\`, and the Colab notebooks in `G:\My Drive\Colab Notebooks\`. Media was checked with `ffprobe`/`ffmpeg` (read-only).
- **Secrets:** `.env` was read for **variable names only**. No key, token or password values appear in this document.
- **Convention:** "unknown" means the files I inspected don't show it. Anything I inferred is labelled **(inferred)**.

---

## 1. Folder tree and what each item does

```text
C:\YT_Shorts_Studio\
├── .env                      Secrets file. Variable names: GEMINI_API_KEY, GDRIVE_BRIDGE_DIR, COLAB_API_TOKEN (values not shown). Gitignored and not tracked by git.
├── .gitignore                Ignores .env, *.mp4/mov/mkv/webm/wav/mp3, *.ass/*.srt, __pycache__/, .venv/, *.log
├── .geminiignore             Keeps AI context small: excludes 00_SHARED_ASSETS/, episode 01_refs/, 02_raw_clips/, 03_export/, 04_api_generated/, .venv, .env, caches
├── AGENTS.md                 Master agent instructions (startup protocol, budget rules, delegation)
├── README_INSTALL.md         3-step install guide for the "upgrade pack" (runs install_studio_upgrades.ps1)
├── STUDIO_MAP.md             Master index: folder map, agents, skills, episode status table
├── inventory.md              This file
│
├── .agents\
│   ├── mcp_config.json       Workspace MCP servers: ffmpeg (@ash_j1997/ffmpeg-mcp-server@latest via npx, 12 tools),
│   │                         yt-dlp (@kevinwatt/yt-dlp-mcp@latest via npx, 5 tools), youtube-api (zubeid-youtube-mcp-server, DISABLED)
│   ├── agents\               7 subagent definitions (prompt files, no code)
│   │   ├── showrunner.md                    model: inherit. Concepts, hooks, story arcs
│   │   ├── prompt-director.md               model: inherit. Nano Banana 3 / Omni / LTX prompts, 6-part structure, max 6 refs
│   │   ├── montage-engineer.md              model: flash. Runs yt_shorts_pipeline.py stitch
│   │   ├── budget-auditor.md                model: flash. Cost dry-runs
│   │   ├── continuity-bible-keeper.md       model: flash. Character and style continuity
│   │   ├── retention-packaging-analyst.md   model: flash. Hooks, loops, safe zones
│   │   └── compliance-policy-auditor.md     model: flash. YPP originality, AI disclosure, music → policy_clearance.json
│   ├── rules\
│   │   ├── 01-budget-guard.md        $100 credit / $10 slice guard, dry-run → confirm gates, Colab shutdown reminder
│   │   ├── 02-windows-ffmpeg.md      (glob: scripts/*.py, **/*.ps1) Windows conventions, 1080x1920 30 fps H.264 crf18 export standard
│   │   ├── 03-prompt-standards.md    Phase 0 engine gate, FLUX 3 / LTX-2.5 anti-drift rules, audio-floor and lead-in rules
│   │   └── 04-editing-style.md       Caption style (Arial, white + yellow active word, MarginV 360), music 0.10–0.14, 30 fps
│   └── skills\               17 skills
│       ├── yt-shorts-director\SKILL.md          (studio-authored) scaffold episode + write prompt_pack.md (Omni/Flow 4x10s format)
│       ├── produce-colab-short\SKILL.md         (studio-authored) Main pipeline, Phases 0–4: FLUX 3 (L4) → LTX-2.5 (A100) → FFmpeg
│       ├── montage-short\SKILL.md               (studio-authored) runs yt_shorts_pipeline.py stitch
│       ├── update-memory\SKILL.md               (studio-authored) refresh STUDIO_MAP / active_context / registry
│       ├── viral-youtube-shorts\                (third-party, vyralcontent/content-skills) Shorts strategy refs + templates
│       ├── youtube-seo-optimize\SKILL.md        (third-party, deeployCO) titles/descriptions/tags
│       ├── cinematic-video-prompt\              (third-party, Rylaispirit) camera/lighting vocabulary refs + 2 bonus skills
│       ├── film-crew\                           (third-party) shot list + per-role references, physics pre-flight
│       ├── ltx-2-5\                             (third-party, benjiyaya) LTX-2.5 prompt formats
│       ├── ffmpeg-skill\                        (third-party, kajisho5) ~50 Python FFmpeg CLI scripts (scripts\*.py, scripts\_common\*.py)
│       ├── faster-whisper-karaoke-silence-cutter\SKILL.md   silence trim + karaoke ASS captions (needs faster-whisper)
│       ├── ffmpeg-lufs-voiceover-mastering\SKILL.md         two-pass loudnorm to -14 LUFS / -1 dBTP
│       ├── youtube-shorts-originality-firstframe-audit\SKILL.md  0–3.2 s black/silence scan, hook strip, metadata strip
│       ├── hyperframes\                         HTML-to-video motion graphics (frame presets, .mjs scripts, fonts)
│       ├── sfxmint\SKILL.md                     CC0 sound-effect search
│       ├── geminiignore-finops\SKILL.md         .geminiignore tuning
│       └── model-handoff\SKILL.md               HANDOFF.md snapshots
│
├── scripts\
│   ├── colab_router.py            (819 lines, stdlib only) Windows → Colab bridge client. --type image|video, --check, --shutdown,
│   │                              dry-run by default, --confirm submits a job, polls status, copies output from Drive, logs to ledger
│   ├── generate_refs_api.py       (595 lines, needs google-genai + python-dotenv) PAID Nano Banana 3 image generator, dry-run by default
│   ├── yt_shorts_pipeline.py      (422 lines) new-episode scaffold, Omni 1.2 Flash cost "estimate", FFmpeg "stitch" (+ --captions, --music)
│   ├── install_studio_upgrades.ps1 (133 lines) winget FFmpeg + yt-dlp, agy plugin install context-mode, git-clones 5 third-party skills
│   └── __pycache__\colab_router.cpython-314.pyc   (2026-12-21 15:12)
│
├── memory-bank\
│   ├── active_context.md          Current state: TEST01 "EXPORTED_V2"
│   ├── characters_registry.md     Karim, Salma, Youssef (realistic_cinematic)
│   └── api_spend_log.json         Ledger: credit_slice_usd 10.0, total_spent_usd 0.0, 9 Colab entries (5 image, 4 video), 0 paid entries
│
├── 00_SHARED_ASSETS\              ALL FIVE SUBFOLDERS ARE EMPTY
│   ├── characters_library\  (0 files)   fonts\ (0)   music\ (0)   sfx\ (0)   style_references\ (0)
│
├── 01_EPISODES\
│   └── TEST01_three_friends_street\
│       ├── policy_clearance.json            compliance verdict PASS, ai_disclosure_required: true
│       ├── 00_prompts\
│       │   ├── prompt_pack.md               Phase 0 table, script (Darija + English subs), FLUX 3 captions, LTX-2.5 prompts, SEO
│       │   ├── retention_audit.md           Retention / safe-zone audit (PASS)
│       │   └── shot_continuity_diff.md      Continuity audit (PASS)
│       ├── 01_refs\                         EMPTY (no Nano Banana 3 / AI Studio refs used)
│       ├── 02_raw_clips\
│       │   ├── 01_banter_walk.mp4           576x1024, 24 fps, 241 frames, 10.04 s, AAC 48 kHz. Byte-identical (MD5) to API file ..._e5c23b.mp4
│       │   └── 02_laugh_punchline.mp4       576x1024, 24 fps, 121 frames, 5.04 s. Byte-identical to ..._dd7a13.mp4
│       ├── 03_final_export\
│       │   ├── TEST01_three_friends_street_final.mp4     v1: 1080x1920 h264 24 fps, 241 frames, 10.10 s
│       │   ├── TEST01_three_friends_street_final_v2.mp4  v2: 1080x1920 h264 24 fps, 361 frames, 15.10 s (current deliverable)
│       │   ├── test01_captions.ass / test01_captions_v2.ass  Hand-styled dual Darija (gold) + English (white) ASS subtitles
│       │   └── first3s_hook_strip.png / first3s_hook_strip_v2.png   1104x480 hook strips
│       └── 04_api_generated\
│           ├── images\  3 character masters + clip1_start s42 / s108 (768x1344), clip1_last_frame.png (576x1024)
│           └── videos\  4 LTX-2.5 clips: v1 pair (a6f235, e54313) and v2 pair (e5c23b, dd7a13)
│
└── .venv\                         Python 3.14.3 venv (from C:\Python314). Packages: google-genai 3.12.0, google-auth 2.63.7,
                                   python-dotenv 1.2.4, requests 2.34.2, pydantic 2.14.4, httpx2, websockets, ... (NO faster-whisper)
```

**Outside the workspace (Google Drive, synced to `G:`):**

```text
G:\My Drive\
├── YT_Shorts_Bridge\                 = GDRIVE_BRIDGE_DIR (also hardcoded default, colab_router.py:42)
│   ├── inputs\                       8 reference PNGs copied by colab_router.py (prefixed <episode>_<clip>_...)
│   ├── outputs\images\               5 FLUX 3 PNGs
│   ├── outputs\videos\               4 LTX-2.5 MP4s
│   └── (endpoint_image.json / endpoint_video.json: NOT present now. The notebooks write them on start and delete them on /shutdown)
└── Colab Notebooks\
    ├── YT_Shorts_FLUX3_Server.ipynb  (5 cells) FLUX 3 image server, L4
    ├── YT_Shorts_LTX25_Server.ipynb  (5 cells) LTX-2.5 video server v2.0, A100 High-RAM
    └── Untitled0.ipynb               1 empty cell, never executed (2026-10-29). Unrelated / unused
```

> [!NOTE]
> The two server notebooks exist **only on Google Drive**. There is no copy in the repo and git doesn't version them.

### Notebook details

| Notebook | Cell | What it does |
| :--- | :--- | :--- |
| `YT_Shorts_FLUX3_Server.ipynb` | 0 (md) | Instructions: pick L4, enable Colab Secrets `COLAB_API_TOKEN` + `HF_TOKEN`, accept the HF license, Run all |
| | 1 | `nvidia-smi`, mount Drive, create bridge dirs, read the 2 secrets from Colab `userdata` (assert only) |
| | 2 | `pip install -U diffusers transformers accelerate safetensors pillow fastapi uvicorn pydantic` + download `cloudflared` (latest) |
| | 3 | Load `black-forest-labs/flux-3-image-klein` via `diffusers.ModularPipeline` + `ComponentsManager.enable_auto_cpu_offload`, dtype vae fp32 / rest bf16 |
| | 4 | FastAPI server on `127.0.0.1:8001` (`/health`, `/submit`, `/status/{id}`, `/shutdown`) with Bearer auth, exposed by a `cloudflared` quick tunnel (`*.trycloudflare.com`). Writes `endpoint_image.json` to Drive. Output name `colab_flux3_<ep>_<name>_<job6>.png` |
| `YT_Shorts_LTX25_Server.ipynb` | 0 (md) | Instructions: A100 + High-RAM, secrets, Run all |
| | 1 | Same GPU / Drive / secrets checks. Model cache dir `/content/models/ltx-2.5` |
| | 2 | `pip install fastapi uvicorn huggingface_hub>=0.27.0 pydantic av scipy einops safetensors accelerate`. `git clone --depth 1 https://github.com/Lightricks/LTX-2.git`, then `pip install -e` for `ltx-core` + `ltx-pipelines`. `cloudflared` |
| | 3 | `snapshot_download("Lightricks/LTX-2.5")`, 5 files (see section 2) |
| | 4 | FastAPI on `127.0.0.1:8000`, same 4 endpoints. Each job runs `python -m ltx_pipelines.distilled ...` as a subprocess (timeout 1200 s). Waits up to 60 s for the ref image to sync from Drive, and fails rather than falling back to text-to-video. Writes `endpoint_video.json`. Output `colab_ltx25_<ep>_<clip>_<job6>.mp4` |

---

## 2. Models, versions and parameters

| Layer | Model (as written in files) | Version / weights | Where | Parameters used |
| :--- | :--- | :--- | :--- | :--- |
| Keyframe images | **FLUX 3 Image Klein**, HF `black-forest-labs/flux-3-image-klein` | No revision pinned (latest at load time). Colab log: diffusers 0.43.0, transformers 5.27.1 | Colab L4 (log: "NVIDIA L4, 23034 MiB") | 768x1344 (multiple of 16), `steps` 16 (server clamps 4–28), seed 42 / 108, up to 10 refs, CPU-offload, bf16 |
| Video + audio | **LTX-2.5 Distilled**, HF `Lightricks/LTX-2.5`, code `Lightricks/LTX-2` (git HEAD, unpinned) | `ltx-2.5-22b-distilled-transformer-bf16`, `gemma4-12b-with-proj-ltx-2.5-bf16` (text encoder), `ltx-2.5-video-vae-conv-bf16`, `ltx-2.5-audio-vae-bf16`, `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0` | Colab A100 (log: "A100-SXM4-80GB") | 576x1024 (multiple of 64), frames 8n+1 (25–257; 241 = 10 s, 121 = 5 s), 24 fps, seed 42, `--quantization fp8-cast --offload cpu`, `--image <ref> 0 <strength>` with strength 1.0 (not exposed by router) |
| Paid images (optional) | **Nano Banana 3**, `gemini-nano-banana-3` via `google-genai` 3.12.0 `client.interactions.create`, api_version v1beta | — | Google Gemini API (paid) | aspect 9:16/1:1/3:4, size 1K/2K/4K/8K (default 2K), thinking minimal/medium/high (default medium), max 14 refs, priced at $0.0336/image flat in code |
| Paid/free video (optional) | **Gemini Omni 1.2 Flash** | — | Google Flow web UI or API | Only appears in cost estimator + prompts. No script calls it |
| Alternative video | **Veo 3.1 Lite** 720p, **Wan 2.2** (Colab L4) | — | Flow / Colab | Mentioned in rules only. No notebook or script exists |
| Captions (ASR) | **faster-whisper** | default size `base`, CPU int8, `language="en"` | Windows PC | **Not installed** in `.venv` or global Python |
| Encoding | **FFmpeg 9.1** full_build (gyan.dev, winget) | NVENC available (h264/hevc/av1_nvenc) | Windows PC | stitch: libx264 crf18 preset medium, 30 fps, AAC 192k 48 kHz |
| Prompt/agent LLM | Antigravity agents (`inherit` / `flash`) | unknown exact model versions | Antigravity IDE | — |

**Local machine:** Windows 11, GPU NVIDIA GeForce GTX 1650 (driver 617.42, 4 GB per rule 02), Python 3.14.3, Node v24.14.0, yt-dlp (winget), `agy` CLI (winget). Rule 02 says i5-8300H, 16 GB RAM (I didn't verify this).

---

## 3. What runs where

| Location | Components |
| :--- | :--- |
| **Windows PC** | `colab_router.py` (HTTP client + file copy), `generate_refs_api.py` (calls paid Gemini API), `yt_shorts_pipeline.py` (scaffold, estimate, FFmpeg stitch, Whisper), `install_studio_upgrades.ps1`, FFmpeg/ffprobe, Google Drive for Desktop sync (`G:`), MCP servers via `npx` (ffmpeg, yt-dlp), Antigravity agents/skills, final montage + captions + loudness + hook strip |
| **Google Colab Pro** | `YT_Shorts_FLUX3_Server.ipynb` (L4), `YT_Shorts_LTX25_Server.ipynb` (A100 High-RAM): model downloads from Hugging Face, FastAPI server, cloudflared tunnel, writing outputs to Drive |
| **Google Drive** | Bridge folder: endpoint discovery JSON, input refs, output media |
| **Web tools** | Colab UI (start runtime, Secrets, Run all). Hugging Face (accept FLUX 3 license, create `HF_TOKEN`). Google AI Studio (Nano Banana 3 free UI, optional). Google Flow (Omni 1.2 Flash / Veo, optional). YouTube Studio (upload + "Altered or synthetic content" toggle). Cloudflare quick tunnels (automatic). |

```mermaid
flowchart LR
  A["Antigravity agents write prompt_pack.md (PC)"] --> B["colab_router.py --type image (PC)"]
  B -->|"refs copied to Drive inputs/"| C["FLUX3 notebook on Colab L4"]
  C -->|"PNG to Drive outputs/images"| D["04_api_generated/images (PC)"]
  D --> E["colab_router.py --type video (PC)"]
  E --> F["LTX25 notebook on Colab A100"]
  F -->|"MP4 to Drive outputs/videos"| G["04_api_generated/videos (PC)"]
  G -->|"ffmpeg last frame"| E
  G -->|"manual copy"| H["02_raw_clips (PC)"]
  H --> I["FFmpeg montage, ASS captions, loudness (PC, commands unknown)"]
  I --> J["03_final_export"]
  J --> K["YouTube upload (web, manual)"]
```

---

## 4. Run commands

### 4.1 Documented commands (from scripts and skills)

```powershell
# Install (README_INSTALL.md)
powershell -ExecutionPolicy Bypass -File .\scripts\install_studio_upgrades.ps1 [-GlobalMcp] [-SkipBinaries] [-SkipPlugin]

# Scaffold / estimate / stitch (yt_shorts_pipeline.py)
python scripts\yt_shorts_pipeline.py new-episode <EP_NAME> --style "Realistic/Cinematic" [--root .] [--force]
python scripts\yt_shorts_pipeline.py estimate --duration 10 --resolution 720p --clips 4 --words 350 --images 4 --max-cost 3.00
python scripts\yt_shorts_pipeline.py stitch --input-dir "01_EPISODES\<EP>\02_raw_clips" --output "01_EPISODES\<EP>\03_export\<EP>_final.mp4" [--captions --whisper-model base] [--music <file> --music-vol 0.12]

# Colab image server (L4). Start YT_Shorts_FLUX3_Server.ipynb first ("Run all")
python scripts\colab_router.py --check --type image
python scripts\colab_router.py --type image --episode <EP> --clip <name> --seed 42 [--steps 16] [--width 768 --height 1344] --ref-image <png> [...up to 10] --prompt "<caption>"            # dry run
python scripts\colab_router.py ... --confirm                                                                                                                                                  # live
python scripts\colab_router.py --shutdown --type image

# Colab video server (A100). Start YT_Shorts_LTX25_Server.ipynb first
python scripts\colab_router.py --check --type video
python scripts\colab_router.py --type video --episode <EP> --clip <name> --frames 241 --width 576 --height 1024 --ref-image <png> --prompt "<prompt>" [--confirm]
ffmpeg -y -sseof -0.1 -i "<clip1.mp4>" -vframes 1 "01_EPISODES\<EP>\04_api_generated\images\clip1_last_frame.png"
python scripts\colab_router.py --shutdown --type video

# Paid Nano Banana 3 (generate_refs_api.py)
.\.venv\Scripts\python.exe scripts\generate_refs_api.py --episode <EP> --prompt "<p>" [--refs a.png b.png] [--aspect 9:16] [--resolution 2K] [--count 1] [--batch jobs.json] [--thinking-level medium] [--max-cost 2.00] --dry-run
.\.venv\Scripts\python.exe scripts\generate_refs_api.py ... --confirm
```

Router network contract: `GET /health`, `POST /submit` (JSON), `GET /status/{job_id}` (polled every 2 s for images / 5 s for video, 1800 s max), `POST /shutdown`. All use `Authorization: Bearer <COLAB_API_TOKEN>`. Drive sync wait for outputs: 60 s.

### 4.2 Runs with evidence (TEST01, 2026-12-21, from `api_spend_log.json` + Drive files)

| Time (UTC) | Type | Clip | Params | Output |
| :--- | :--- | :--- | :--- | :--- |
| 12:30 | image | 00_char_karim_master | 768x1344, 16 steps, seed 42, no refs | `..._karim_master_ad9d0b.png` |
| 12:31 | image | 00_char_salma_master | same | `..._salma_master_1ee75f.png` |
| 12:33 | image | 00_char_youssef_master | same | `..._youssef_master_e76f06.png` |
| 12:35 | image | clip1_start_s42 | seed 42, 3 refs (Karim, Salma, Youssef in that order) | `..._clip1_start_s42_7f9ecb.png` |
| 12:36 | image | clip1_start_s108 | seed 108, same 3 refs | `..._clip1_start_s108_224e73.png` (chosen) |
| 13:29 | video | 01_banter_walk (v1) | logged as 241 frames, seed 42 | `..._a6f235.mp4`: **actual file is 121 frames / 5.04 s** |
| 13:36 | video | 02_laugh_punchline (v1) | 121 frames | `..._e54313.mp4` |
| 15:17 | video | 01_banter_walk (v2) | 241 frames, ref = clip1_start_s108 | `..._e5c23b.mp4` (241 frames, 10.04 s) |
| 15:19 | video | 02_laugh_punchline (v2) | 121 frames, ref = clip1_last_frame.png | `..._dd7a13.mp4` (121 frames) |

The prompts used match `prompt_pack.md` (inferred). The literal command lines weren't saved anywhere. **Unknown:** the exact commands used for last-frame extraction, the final montage (v1 and v2), caption burn-in, loudness mastering, metadata strip, and the hook strips. No script in the repo produces 24 fps NVENC output, so these were ad-hoc FFmpeg commands (inferred).

---

## 5. Every manual step (current workflow)

1. **One-time setup:** install Python, FFmpeg, yt-dlp, Node, Google Drive for Desktop (mapped to `G:`), and run `install_studio_upgrades.ps1`. Create `.env` with `GEMINI_API_KEY`, `GDRIVE_BRIDGE_DIR`, `COLAB_API_TOKEN`.
2. **One-time, web:** on Hugging Face, accept the FLUX 3 Image Klein license and create an `HF_TOKEN`. Access requirements for `Lightricks/LTX-2.5` are unknown.
3. **One-time, Colab:** add Colab Secrets `COLAB_API_TOKEN` (must match `.env`) and `HF_TOKEN`, and turn **Notebook access ON** for each, in **both** notebooks.
4. Write the brief and approve the Phase 0 engine choice (user STOP gate).
5. Review and approve `prompt_pack.md` + audits.
6. Approve the image dry-run quote (STOP gate).
7. **Colab, web:** open `YT_Shorts_FLUX3_Server.ipynb`, set runtime to L4, Run all, and wait for "IMAGE SERVER READY" (~2–3 min). Reply OK.
8. Run image jobs with `--confirm`, then `--shutdown --type image`. Check in Colab that the runtime actually disconnected.
9. **Visual review:** pick the winning seed (TEST01: s108).
10. Approve the video dry-run quote (STOP gate).
11. **Colab, web:** open `YT_Shorts_LTX25_Server.ipynb`, set runtime to A100 + High-RAM, Run all, wait for "SERVER READY". Reply OK.
12. Generate clip 1. Check the telemetry (`used_ref_image`, `actual_num_frames`) by eye.
13. Extract `clip1_last_frame.png` with FFmpeg, then **visually check** that all characters are in frame.
14. Generate clip 2, check telemetry, then `--shutdown --type video`.
15. **Copy and rename** the chosen clips from `04_api_generated\videos\` to `02_raw_clips\` (done manually for TEST01; the files are byte-identical).
16. Montage: concat (1 boundary frame trimmed, inferred from 241+121 = 362 → 361 frames), scale to 1080x1920, ASS captions (hand-written Darija/English), loudness to -14 LUFS, metadata strip, hook strip. Exact commands are unknown.
17. Review the final export and hook strip.
18. **YouTube Studio, web:** upload, paste the title/description/tags/pinned comment from `prompt_pack.md` §6, set **"Altered or synthetic content: YES"**. Upload status: unknown (no evidence it has happened).
19. Run `/update-memory` (STUDIO_MAP, active_context, registry).

---

## 6. Errors, inconsistencies, missing parts and TODOs

There are **no literal `TODO` / `FIXME` / `XXX` markers** in the studio-authored files (scripts, rules, agents, studio skills, memory bank, episode files). I didn't audit the vendored third-party skill code (`ffmpeg-skill`, `hyperframes`, etc.) line by line. Below are the problems I found.

### 6.1 Errors or likely bugs

| # | Where | Problem |
| :--- | :--- | :--- |
| E1 | `03_final_export/TEST01_three_friends_street_final_v2.mp4`; rule `.agents/rules/03-prompt-standards.md:52-54` | Measured mean volume is **-66.4 dB at 0–1 s and -52.7 dB at 1–2 s** (raw clip 1: -78 dB at 0–1 s). The rule requires audio above -35 dB from 0.0 s. The final Short opens in near-silence. |
| E2 | same file; rule `03-prompt-standards.md:51` | First caption (speech) starts at **2.65 s** (`test01_captions_v2.ass:16`). The rule allows a 0.8–1.2 s maximum lead-in, and the script planned 1.4 s (`prompt_pack.md:30`). |
| E3 | `01_EPISODES/TEST01_three_friends_street/00_prompts/retention_audit.md:7`, `policy_clearance.json:3` | Both audits say PASS for the "0.0 s audio hook", but the measurements in E1/E2 contradict this. The audits were written before generation and weren't re-checked against the output (inferred). |
| E4 | `memory-bank/api_spend_log.json:106` | The v1 `01_banter_walk` entry records `frames: 241`, but the file `..._a6f235.mp4` contains **121 frames (5.04 s)**. The router logs the *requested* frames (`colab_router.py:699-711`), not the server's `actual_num_frames`. |
| E5 | `YT_Shorts_FLUX3_Server.ipynb` cell 4 (`_run_flux3_job`, ref loop) | A missing reference image is **skipped without an error** (`if p.exists()`), and there's no Drive-sync wait. A job can therefore run with fewer refs than requested and still report "done". The LTX notebook has a strict 60 s wait; FLUX doesn't. |
| E6 | `YT_Shorts_FLUX3_Server.ipynb` cell 4 | The FLUX job status doesn't report which refs were used, so the router can't verify them. |
| E7 | `YT_Shorts_FLUX3_Server.ipynb` cell 4 vs cell 4 docstring | Steps are clamped to 4–28, but the field description says "range 4-16". |
| E8 | `YT_Shorts_FLUX3_Server.ipynb` cell 2 output | pip conflict: `datasets 5.0.1 requires huggingface-hub<2.0` but 2.8.0 is installed. Also "Disabling torchao (needs >=0.15.0, found 0.10.0)". |
| E9 | `YT_Shorts_FLUX3_Server.ipynb` cell 3 output | ComponentsManager loaded the **prompt upsampler (`flux-3-image-klein-pup`)** and reported duplicate load_id warnings. The comment and rule 03 say `pup` is disabled or not needed. Whether it is used at inference: unknown. |
| E10 | both notebooks, cell 4 (tunnel loop) | After the tunnel URL is found, cloudflared's stdout pipe is never read again. If its log fills the buffer, the tunnel could stall (potential issue, not observed). |
| E11 | `scripts/yt_shorts_pipeline.py:190` | Whisper is hard-coded to `language="en"`, so Darija dialogue (TEST01) would be transcribed wrongly. |
| E12 | `scripts/yt_shorts_pipeline.py:189` and `.venv` | `faster-whisper` isn't installed (venv or global Python), so `stitch --captions` currently fails with an ImportError message. |
| E13 | `scripts/yt_shorts_pipeline.py:153` | "remaining" is computed from a hard-coded $100 and ignores `api_spend_log.json` and the $10 slice. |
| E14 | `scripts/colab_router.py:200` | Sends an `ngrok-skip-browser-warning` header, but both servers use cloudflared. Harmless leftover. |
| E15 | `scripts/install_studio_upgrades.ps1:59` | Says Node **24.15.0+** is required; installed Node is **v24.14.0**. |
| E16 | Colab notebooks | Nothing is pinned: diffusers/transformers `-U`, LTX-2 git HEAD, HF snapshots without a revision, cloudflared `latest`. Runs aren't reproducible across days. |

### 6.2 Inconsistencies between docs, rules and reality

| # | Where | Problem |
| :--- | :--- | :--- |
| I1 | `scripts/yt_shorts_pipeline.py:7,92`, `STUDIO_MAP.md:16`, `.agents/skills/montage-short/SKILL.md:17`, `.agents/agents/montage-engineer.md:10,16`, `.geminiignore:13` | They all use `03_export/`. The real folder (and `produce-colab-short`) uses `03_final_export/`. Result: `.geminiignore` doesn't exclude the final exports, and `new-episode` creates the wrong folder. |
| I2 | `scripts/yt_shorts_pipeline.py:92` | `new-episode` doesn't create `04_api_generated/{images,videos}`. The router and `generate_refs_api.py` create them on demand. |
| I3 | `.agents/rules/02-windows-ffmpeg.md:10-11`, `.agents/rules/04-editing-style.md:8`, `yt_shorts_pipeline.py:284` | Rules require 30 fps and "always use `yt_shorts_pipeline.py stitch`". The actual finals are **24 fps** and weren't made with `stitch` (inferred from fps). The `produce-colab-short` Phase 4 says NVENC; `stitch` uses libx264. |
| I4 | `.agents/skills/montage-short/SKILL.md:15-17` vs `.agents/skills/produce-colab-short/SKILL.md:123-131` | `montage-short` only calls `stitch`. Phase 4 expects NVENC, loudness mastering, karaoke captions and an audit, which `montage-short` doesn't do. |
| I5 | `.agents/rules/01-budget-guard.md:38` vs `scripts/generate_refs_api.py:441-449` | The rule requires `--execute` + an interactive typed `YES`. The script uses `--confirm` with no YES prompt. `confirm_paid_spend()` exists at `yt_shorts_pipeline.py:369` but **nothing calls it**. |
| I6 | `.agents/rules/01-budget-guard.md:38` vs `scripts/yt_shorts_pipeline.py:400` | The rule says the default `--max-cost` is $2.00. `estimate` defaults to **$3.00**. |
| I7 | `scripts/generate_refs_api.py:39` | One flat price ($0.0336) for 1K–8K. Whether real pricing varies by size: unknown. |
| I8 | `STUDIO_MAP.md:23-24` | Lists `montage-engineer` and `budget-auditor` as `inherit`. The agent files say `model: flash` (`montage-engineer.md:4`, `budget-auditor.md:4`). |
| I9 | `STUDIO_MAP.md:14` | Describes `colab_router.py` as an "LTX-2.5 bridge" only. It also handles `--type image` (FLUX 3). |
| I10 | `.agents/skills/yt-shorts-director/SKILL.md:10-13`, `.agents/agents/prompt-director.md` | Still built around Omni/Flow `4 x 10s`, `[character_X_image_N]` tags and max 6 refs. The current Colab pipeline uses `241f+121f`, `<ref_image_N>` and up to 10 refs. |
| I11 | `memory-bank/characters_registry.md:8,20,32` | Status still `LOCKED_PRE_GENERATION`, although the masters were generated. |
| I12 | `memory-bank/characters_registry.md:11,23,35` | Library folders `00_SHARED_ASSETS/characters_library/char_*_01/` **don't exist**. The master PNGs were never copied into the shared library. |
| I13 | `memory-bank/active_context.md:7` | Says `-14.32 LUFS`. I measured **-14.0 LUFS integrated** (true peak -1.0 dBFS) with `ebur128`. The small difference may come from the measurement method (unknown). |
| I14 | `memory-bank/active_context.md` | There's no "next step" line, although `update-memory/SKILL.md:12` requires one. |
| I15 | `colab_router.py` docstring vs rule 03 §9 | The router prints telemetry but doesn't enforce the "hard STOP on mismatch". A person has to check it. |

### 6.3 Missing parts

| # | Missing |
| :--- | :--- |
| M1 | The Colab notebooks aren't in the repo or git (they live only in `G:\My Drive\Colab Notebooks\`). |
| M2 | No script or saved command for the final montage, last-frame extraction, ASS caption creation, loudness mastering, metadata strip or hook strip. |
| M3 | `00_SHARED_ASSETS/` is completely empty: no music, sfx, fonts, style references or character library. |
| M4 | No `.env.example` (`.geminiignore` whitelists one, but it doesn't exist). |
| M5 | No `requirements.txt` or other dependency manifest for `.venv` or the Colab notebooks. |
| M6 | No `HANDOFF.md`, no upload log, no post-publish analytics file. |
| M7 | No automated tests for any script. |
| M8 | The router doesn't pass `ref_image_strength` or `frame_rate` (server defaults are 1.0 and 24). |
| M9 | No Omni 1.2 Flash / Veo / Wan 2.2 integration, despite the references in rules 01/03. |
| M10 | Episode `EP01_penguin_mint_tea` and `char_penguin_01` were deleted in commit `99dc653`. Nothing in `STUDIO_MAP.md` mentions them. |

---

## 7. What has never been run (or has no evidence of running)

| Item | Status | Evidence |
| :--- | :--- | :--- |
| `generate_refs_api.py --confirm` (paid Nano Banana 3) | **Never run live** | No Nano Banana entries in `api_spend_log.json`, `total_spent_usd: 0.0`, `01_refs/` empty. Dry runs: unknown |
| `yt_shorts_pipeline.py stitch` | No evidence | Finals are 24 fps; `stitch` forces 30 fps. Default output `output/` doesn't exist |
| `stitch --captions` | **Cannot have run** in this environment | `faster-whisper` isn't installed |
| `stitch --music` | No evidence | `00_SHARED_ASSETS/music/` is empty |
| `yt_shorts_pipeline.py new-episode` | Not used for TEST01 (inferred) | TEST01 has `03_final_export`, not `03_export`. The skill's PowerShell scaffold was used instead (inferred) |
| `yt_shorts_pipeline.py estimate` | unknown | No log |
| `install_studio_upgrades.ps1` | unknown (probably run) | The 5 skills, FFmpeg, yt-dlp and agy are installed, but the script doesn't log anything |
| `colab_router.py --type image/video --confirm` | **Run** (9 jobs) | Ledger + Drive files |
| `colab_router.py --check` / `--shutdown` | Run (shutdown confirmed for video, per `active_context.md:5`) | Image shutdown: unknown |
| Nano Banana 3 in AI Studio (web) | No evidence | `01_refs/` empty |
| Google Flow / Omni 1.2 Flash / Veo 3.1 Lite | No evidence | No clips from them |
| Wan 2.2 on Colab | Never | No notebook exists |
| Skills `hyperframes`, `sfxmint`, `model-handoff`, `geminiignore-finops` | No evidence | No output artifacts |
| Skill `faster-whisper-karaoke-silence-cutter` | **Cannot have run** here | Needs faster-whisper. Captions are hand-written, not word-highlighted karaoke |
| Skills `ffmpeg-lufs-voiceover-mastering`, `youtube-shorts-originality-firstframe-audit` | Possibly (unknown) | Loudness hits -14 LUFS and hook strips exist, but no reports or commands were saved |
| Vendored `ffmpeg-skill` scripts | unknown | — |
| MCP `youtube-api` | Never (disabled) | `mcp_config.json` |
| MCP `ffmpeg` / `yt-dlp` | unknown | — |
| `Untitled0.ipynb` | Never executed | Empty cell, `execution_count: null` |
| Notebook cell 4 (both servers) | Run (outputs show "SERVER READY") | Saved while still running, so `execution_count` is null |
| YouTube upload of TEST01 | unknown / no evidence | — |

---

## 8. Unknowns (not guessed)

- Exact FFmpeg commands for the final v1/v2 exports, captions, loudness, metadata strip and hook strips.
- Whether TEST01 was uploaded to YouTube, and any analytics.
- Hugging Face access terms for `Lightricks/LTX-2.5`.
- Actual Colab Compute Units used (the ledger stores only estimates such as "~0.2-0.5").
- Whether the FLUX prompt upsampler (`pup`) influenced outputs.
- Exact Antigravity model versions behind `inherit` / `flash`.
- Whether the Nano Banana 3 price differs by resolution.
- Why the v1 `01_banter_walk` came out at 121 frames. The likely cause is the older notebook version (the v2 notes mention "Full 241-Frame Support"), but the v1 notebook code no longer exists.
- Whether `estimate`, `--check --type image` or `--shutdown --type image` were ever run.
