# Studio Workflow Blueprint for Amazon KDP (Handoff Spec)

- **Generated:** 2026-12-24
- **Source Architecture:** `YT_Shorts_Studio` v2.1 (battle-tested Windows 11 + Google Drive Bridge + Colab Pro + Gemini API stack)
- **Target Workspace:** Amazon KDP AI Production Studio on **Windows 11 (PowerShell 5.1 / Python 3.14)**
- **Target Engines:** **FLUX 3 Image Klein** on **Colab Pro A100** (`$0.00` GCP API) + **Nano Banana 3** (`gemini-nano-banana-3`, Free Google AI Studio UI first / gated Gemini API fallback)
- **Target Product Tracks:** **Coloring Books** (B&W interior + full-color cover) & **Children's Storybooks** (full-color picture books, ages 3–8)
- **Secrets Policy:** **Variable names ONLY** appear in this document (`GEMINI_API_KEY`, `GDRIVE_BRIDGE_DIR`, `COLAB_API_TOKEN`, `HF_TOKEN`). Zero key, token, or password values are included.

> **Direct Instruction for the Receiving Antigravity Agent:**
> Read this blueprint end-to-end as your architectural and operational specification for scaffolding a clean, cost-protected **Amazon KDP Studio** workspace. Do **not** blindly copy video-specific pieces (FFmpeg, LTX-2.5, Whisper, 9:16 Reels framing) — adapt the proven v2.1 bridge, approval gates, budget guard, FinOps rules, pinned environments, sidecar verification, and QA/compliance gates strictly to **print-ready Amazon KDP book production**. Start by completing **Section 7** (ask the 3 scoping questions before scaffolding).

---

## 1. Studio OS Architecture (Antigravity Operating Model)

Mirror the token-efficient, approval-gated operating model proven in `YT_Shorts_Studio`:

```text
C:\KDP_Studio\
├── .env                          Secrets (gitignored; variable names only: GEMINI_API_KEY, GDRIVE_BRIDGE_DIR, COLAB_API_TOKEN)
├── .env.example                  Committed empty template (variable names only)
├── .gitignore                    Ignores .env, *.png/jpg/pdf/psd, exports, __pycache__/, .venv/, *.log
├── .geminiignore                 FinOps context guard (excludes heavy images/PDFs, exports, 00_SHARED_ASSETS/, .venv/, .env)
├── AGENTS.md                     Master agent instructions (startup protocol, $0 default, PowerShell 5.1, delegation)
├── KDP_MAP.md                    Master index (< 100 lines: folder map, agents, skills, book tracker table)
├── requirements.txt              Local Windows .venv pins (Python 3.14.3)
├── publish_checklist.md          Human-readable KDP pre-publish compliance checklist
│
├── .agents\
│   ├── rules\
│   │   ├── 01-budget-guard.md           $100 GCP credit / $10 slice guard, dry-run -> confirm -> YES gates, Colab shutdown
│   │   ├── 02-windows-print-pipeline.md Windows 11 PowerShell 5.1 rules, 300 DPI / bleed / PDF export standards
│   │   ├── 03-prompt-standards.md       Phase 0 engine selector, FLUX 3 pup rules, Nano Banana 3 prompt rules, seed locks
│   │   └── 04-kdp-compliance-style.md   KDP AI-Generated Content disclosure, commercial licenses, typography & safe zones
│   ├── agents\
│   │   ├── book-director.md             model: inherit  (concepts, outlines, page-by-page storyboards, KDP niches)
│   │   ├── prompt-director.md           model: inherit  (FLUX 3 Klein + Nano Banana 3 prompts, locked style/char traits)
│   │   ├── continuity-bible-keeper.md   model: flash    (character/style consistency via characters_registry.md)
│   │   ├── print-layout-engineer.md     model: flash    (trim size, 0.125" bleed, spine math, 300 DPI PDF assembly)
│   │   ├── budget-auditor.md            model: flash    (cost dry-runs via budget.py, CU/USD estimates, Zero-Waste routing)
│   │   └── kdp-compliance-auditor.md    model: flash    (KDP AI disclosure, license audit, trademarks -> publish_checklist.json)
│   └── skills\
│       ├── produce-kdp-book\SKILL.md    End-to-end Phases 0–6 orchestrator
│       ├── kdp-print-qa\SKILL.md        Local PDF/DPI/bleed/margin/spine verification ($0)
│       ├── update-memory\SKILL.md       Refresh KDP_MAP.md, active_context.md, characters_registry.md
│       ├── geminiignore-finops\SKILL.md Tune .geminiignore to protect context window
│       └── model-handoff\SKILL.md       Bounded (<1,500 token) HANDOFF.md snapshots between sessions
│
├── memory-bank\
│   ├── active_context.md         Current book, current phase, budget spent, single next step
│   ├── characters_registry.md    Recurring characters & series style bibles (locked anchors + master PNG paths)
│   └── api_spend_log.json        Active $10.00 credit slice ledger (tracks BOTH paid USD API & $0.00 Colab CU runs)
│
├── 00_SHARED_ASSETS\             Reusable assets across books (excluded from AI context by .geminiignore)
│   ├── characters_library\
│   ├── style_references\
│   ├── fonts\                    Commercial-safe kid-friendly & cover TTF/OTF fonts for local vector typesetting
│   └── templates\                KDP trim/cover templates (CSV/JSON specs)
│
├── 01_BOOKS\
│   └── <BOOK_SLUG>\
│       ├── 00_prompts\           Visible to agents (prompt_pack.md, book_spec.json with track, story_text.json for vector typesetting, continuity_audit.md)
│       ├── 01_refs\              Manual free Google AI Studio UI assets (Nano Banana 3, $0)
│       ├── 02_pages_raw\         Approved/selected page PNGs ready for PDF layout
│       ├── 03_final_export\      Print-ready interior PDF, wrap cover PDF, qa_report.json, publish_checklist.json
│       └── 04_api_generated\
│           └── images\           ISOLATED destination for all Colab FLUX 3 & paid Nano Banana 3 API outputs + sidecar .json
│
├── scripts\
│   ├── budget.py                 Stdlib-only single source of truth for pricing, $10 slice ledger, YES gate
│   ├── colab_router.py           Stdlib-only Windows -> Google Drive -> Colab Pro bridge client (--check, --confirm, --shutdown)
│   ├── generate_refs_api.py      Approval-gated Nano Banana 3 API image generator (--dry-run default, --batch support)
│   ├── kdp_pipeline.py           Book folder scaffold, trim/bleed/spine calculator, 300 DPI print PDF assembler
│   ├── qa_gate.py                Blocking local print QA gate (DPI, trim+bleed, margins, page count -> qa_report.json)
│   └── check_publish_ready.py    Blocking KDP pre-publish validator (AI disclosure, licenses, human_approved: true)
│
├── colab\                        VERSION-CONTROLLED IN GIT (never leave notebooks only on Google Drive!)
│   ├── KDP_FLUX3_Server.ipynb    A100-tuned FLUX 3 Image Klein FastAPI server + Direct Drive-Batch Queue cell
│   ├── requirements-flux.txt     Exact pinned Python packages for FLUX 3
│   └── versions.md               Pinned HF revisions, Colab/local package manifests, empirical notes
│
└── tests\                        Automated unit tests (budget guard, router mismatch verification, QA & publish gates)
```

### Key `AGENTS.md` Startup Protocol (Token-Saving FinOps)
1. **NEVER scan the entire `01_BOOKS/` directory tree.**
2. At session start, read **ONLY** `KDP_MAP.md` and `memory-bank/active_context.md`.
3. Read `memory-bank/characters_registry.md` **ONLY** when reusing a recurring character or series style.
4. Read a specific book's `00_prompts/prompt_pack.md` **ONLY** when actively working on that book.
5. **Default spend is `$0.00`.** All commands must be **Windows 11 PowerShell 5.1** compatible (no `&&`/`||`, no bash-only flags).
6. **`.geminiignore` alignment:** Ensure `.geminiignore` excludes the **exact** output folder names used by `kdp_pipeline.py` (e.g., `01_BOOKS/*/03_final_export/`, `01_BOOKS/*/04_api_generated/`, `01_BOOKS/*/02_pages_raw/`, `01_BOOKS/*/01_refs/`). Keep `01_BOOKS/*/00_prompts/` visible.

---

## 2. Dual-Engine Stack & Phase 0 Smart Engine Selector

### 2.1 Engine 1 — FLUX 3 Image Klein on Colab Pro A100 (`$0.00` GCP API)

| Attribute | Verified Value (from `YT_Shorts_Studio` v2.1) |
| :--- | :--- |
| Hugging Face Repo | `black-forest-labs/flux-3-image-klein` (5.6B distilled, up to **10 reference images**) |
| Verified Pinned Revision | `3b767ff9b5261d71645e2ec49d87d298d955238d` *(companion `flux-3-image-klein-pup` referenced via `modular_model_index.json`)* |
| Commercial License | **FLUX Kommunity License v1.0** (commercial-safe under `$5M/yr` revenue; requires accepting HF terms once + `HF_TOKEN` in Colab Secrets) |
| Loader Pattern | `diffusers.ModularPipeline.from_pretrained(MODEL_ID, revision=MODEL_REVISION, components_manager=manager)` + `pipe.load_components(dtype={"vae": torch.float32, "default": torch.bfloat16})` |
| Exact Colab Python Pins (`requirements-flux.txt`) | `diffusers==0.43.0`, `transformers==5.27.1`, `huggingface-hub==2.8.0`, `accelerate==1.16.0`, `safetensors==0.8.0`, `pillow==13.0.0`, `fastapi==0.168.1`, `uvicorn==0.58.0`, `pydantic==2.14.4` |
| Known Harmless Warnings | `datasets 5.0.1` vs `huggingface-hub 2.8.0` pip resolver warning; `torchao 0.10.0` disabled warning (`diffusers` wants `>=0.15.0`). Neither breaks generation. |
| Critical Env Isolation Rule | **NEVER** share a Python environment between FLUX 3 (`transformers==5.27.1`) and any other model requiring older `transformers` (e.g., LTX-2.5 requires `>=5.8.0,<5.15`). |
| Dimensions & Parameters | Width & height MUST be **multiples of 16** (`max(256, (dim // 16) * 16)`); `steps` clamped **`4–16`** (default `16`); `torch.Generator(device="cpu").manual_seed(seed)`; up to `10` reference images via `kwargs["image"] = loaded_refs if len > 1 else loaded_refs[0]`; pass `output=["images", "prompt"]` to capture the upsampled caption. |

#### Adapting from Colab L4 (24GB) to Colab Pro A100 (40GB / 80GB)
- **Source baseline (L4 24GB, ~2.73 CU/hr):** Used `ComponentsManager().enable_auto_cpu_offload(device="cuda")` to keep peak VRAM safely below 22.5 GB at `864x1536`.
- **Target (A100, ~9.59 CU/hr):**
  - On **A100-40GB**: keep `manager.enable_auto_cpu_offload(device="cuda")` as the safe default — especially when generating larger KDP print aspect ratios/resolutions.
  - On **A100-80GB**: direct GPU residency (skipping CPU offload, or toggling via a notebook flag `USE_CPU_OFFLOAD = vram_gb < 60`) avoids CPU↔GPU transfer overhead and significantly speeds up **24–50+ page interior batches** (saving Compute Units per book).
  - Always check actual VRAM dynamically with `nvidia-smi --query-gpu=name,memory.total --format=csv,noheader` in Cell 1 before choosing residency vs offload.
  - Print resolution note: Generate at clean multiples of 16 sized for the book's exact aspect ratio (e.g., for 8.5×11" portrait ≈ `0.773` ratio, test exact VRAM limits before pushing >2MP), then apply local crisp upscaling if needed to hit **≥ 300 effective DPI** at final trim + bleed inches.

#### Verified FLUX 3 `pup` (Prompt Upsampler) Rules
1. `ModularPipeline` (`diffusers==0.43.0`) **always runs `pup`** on every request and returns expanded prose using `"the first image"`, `"the second image"`, etc. (not literal `<ref_image_0>` tags).
2. Send short, clear **natural-language prose** referencing `"the first image"`, `"the second image"`, etc. **Never** pass raw `[y_min, x_min, y_max, x_max]` bracket arrays into a `pup`-enabled call.
3. Because `pup` downscales references (`~512x512`) when 3+ refs are passed, **always repeat locked character traits, wardrobe, line weight/style, color palette, and key props in words** inside every prompt.
4. **Anti-clipping background-plate phrasing:** When combining a character master with a background/room reference, NEVER write `"inside the exact ... Preserve the [table/objects]..."` — that pixel-locks the plate and clips or drops the character. Frame the subject comfortably in the foreground matching the decor/lighting of the reference scene.

**Best KDP Fit:** High-volume consistent interior illustrations, children's picture book pages (up to 10 locked character/style refs), coloring book line-art batches, repeatable seed control at **`$0.00` GCP API cost**.

---

### 2.2 Engine 2 — Nano Banana 3 (`gemini-nano-banana-3`)

| Attribute | Verified Value (from `YT_Shorts_Studio` v2.1) |
| :--- | :--- |
| Free Tier Route (Default) | Google AI Studio Web UI (Pro daily quota, `$0.00`) -> manual save into `01_BOOKS/<BOOK_SLUG>/01_refs/` |
| Paid API Route (Gated) | `scripts/generate_refs_api.py` -> outputs isolated into `01_BOOKS/<BOOK_SLUG>/04_api_generated/images/` |
| Local `.venv` Pins (`requirements.txt`, Python `3.14.3`) | `google-genai==3.12.0`, `google-auth==2.63.7`, `python-dotenv==1.2.4`, `requests==2.34.2`, `pydantic==2.14.4` |
| API Client Setup | `genai.Client(api_key=api_key, http_options={"api_version": "v1beta", "timeout": 300_000})` |
| Exact API Call Pattern | `client.interactions.create(model="gemini-nano-banana-3", input=payload, response_modalities=["image"], generation_config={"thinking_level": "minimal\|medium\|high"}, response_format={"type": "image", "mime_type": "image/png", "aspect_ratio": aspect, "image_size": resolution})` |
| Multimodal Input Format | 0 refs: plain prompt string. 1–**14 refs**: list of `{"type": "image", "mime_type": ..., "data": base64_str}` followed by `{"type": "text", "text": prompt}`. |
| Response Extraction | Check `interaction.output_image.data`, with fallback scan over `interaction.steps` (`step.type == "model_output"`, `item.type == "image"`), base64-decoded to PNG. |
| Batch Mode | Supports single CLI flags AND `--batch jobs.json` (`[{prompt, out, aspect, resolution, refs, count, thinking_level}]`). |
| Verified Per-Image Pricing (`2026-12-21`, `scripts/budget.py`) | `1K`: **`$0.0336`** \| `2K`: **`$0.0504`** \| `4K`: **`$0.1130`** \| `8K`: **`$0.3402`** |

#### KDP Aspect Ratio Adaptation Note
`YT_Shorts_Studio` limited `VALID_ASPECTS` to `("9:16", "1:1", "3:4")`. For KDP, expand `VALID_ASPECTS` to cover book cover, interior, and Amazon A+ Content ratios supported by the Gemini API (e.g., `2:3`, `3:4`, `4:5`, `1:1`, `16:9` — **verify supported enum values against live Gemini API docs before hardcoding**).

**Best KDP Fit:** Book covers requiring **crisp rendered typography/titles**, back-cover compositions, hero illustrations, Amazon A+ Content banners, and 4K/8K detail masters. Always try Free AI Studio UI first (`$0`) before touching paid API credits.

---

### 2.3 Phase 0 — Mandatory Smart Engine Selector Gate

Before generating **any** image for a new book, present this decision table to the user and **STOP** for explicit approval:

| KDP Asset Type | Default Engine (Zero-Waste First) | Secondary / Escalation Option | Why |
| :--- | :--- | :--- | :--- |
| Coloring Book Style Anchor & Line-Art Interior Pages (30–50 pages) | **FLUX 3 Image Klein (Colab Pro A100, Mode B Drive-Batch)** (`$0` API) | Nano Banana 3 (if ultra-clean text/labels needed) | Repeatable line weight, pure B&W ink control, zero API burn |
| Children's Storybook Character Masters & Style Anchor | **FLUX 3 Image Klein (Colab Pro A100, Mode A)** (`$0` API) | Nano Banana 3 (Free AI Studio UI) | Lock series look, palette & anatomy before batching |
| Children's Storybook Interior Illustrations (24–36 text-free pages, negative-space text zone) | **FLUX 3 Image Klein (Colab Pro A100, Mode B Drive-Batch)** (`$0` API) | Paid Nano Banana 3 (hero spreads only) | Fast consistent batch, up to 10 refs, no API burn |
| Front/Back Covers & Title Typography (both tracks) | **Nano Banana 3 (Free AI Studio UI -> `01_refs/`)** | Paid Nano Banana 3 (`2K`/`4K`, gated API) | Crisp typography & cover-level polish |
| Amazon A+ Content Banners | **Nano Banana 3 (Free AI Studio UI -> `01_refs/`)** | Paid Nano Banana 3 (`2K`/`4K`, gated API) | Clean marketing text & layout fidelity |

---

### 2.4 Product Track Specifications: Coloring Books vs. Children's Storybooks

#### Track A — Coloring Books (Paperback, B&W Interior + Full-Color Cover)
- **Standard Trim Sizes:**
  - `8.5" × 11"` (portrait classic): bleed PDF = `8.625" × 11.25"` (**`2588 × 3375 px`** @ 300 DPI).
  - `8.5" × 8.5"` (square bold-and-easy): bleed PDF = `8.625" × 8.75"` (**`2588 × 2625 px`** @ 300 DPI).
- **Single-Sided Layout Rule:** Place line-art illustrations on **odd pages** and keep **even pages** as intentional blank or light bleed-through backing pages (e.g., 40 illustrations ≈ **`84–88` total interior pages**, including Title Page, "This Book Belongs To", Color Test Page, and Thank-You Page).
- **Paper & Spine Baseline:** B&W interior on **White 55 lb paper** (`0.002252"` per page baseline — always verify final spine width against the current KDP Cover Calculator).
- **FLUX 3 Line-Art Lock:** Pass 1–2 locked style-anchor references into every batch page and repeat in prose: **bold uniform pure black ink outlines, pure white background, fully closed shapes, zero grayscale shading, zero gradients, zero halftones, zero text**.
- **Local `$0` Post-Processing (`kdp_pipeline.py`):** Run an optional crisp contrast/threshold pass to strip accidental gray smudges so B&W printing stays razor clean. Maintain a generous **`≥ 0.5"` inner gutter margin** so readers can color comfortably near the spine.
- **Back-Cover Barcode Zone:** Keep a clear white/uncluttered **`2.0" × 1.2"`** box at the bottom-right (`0.25"` from trim edge).

#### Track B — Children's Storybooks (Paperback Full-Color Picture Books, Ages 3–8)
- **Standard Trim Sizes:**
  - `8.5" × 8.5"` (most popular picture book square): bleed PDF = `8.625" × 8.75"` (**`2588 × 2625 px`** @ 300 DPI).
  - `8.5" × 11"` (portrait): bleed PDF = `8.625" × 11.25"` (**`2588 × 3375 px`** @ 300 DPI).
  - `11" × 8.5"` (landscape option).
- **Page Count & Binding:** Standard **`24–36` pages** (KDP paperback minimum is `24` pages; hardcover requires `75+` pages, so default to **paperback**).
- **Paper & Spine Rule:** **Premium Color** (`0.002347"`/page baseline) or **Standard Color** (`0.002252"`/page baseline). **Critical KDP rule: NO spine text is allowed under `79` pages** — typical 24–36 page storybooks MUST leave the spine blank (color-wrapped only).
- **Multi-Character Consistency (FLUX 3 Up to 10 Refs):** Lock individual character masters (`00_char_<name>_master.png`) + style anchor in Phase 2 (`2` seeds: `42` and `108`), then pass them into Mode B Drive-Batch while repeating exact character traits, outfits, colors, and props in natural-language prose (`pup` rule).
- **Zero AI Gibberish — Negative-Space + Local Vector Typesetting Rule:** **NEVER** generate interior story text inside FLUX 3 illustrations. Every interior prompt must reserve a clean **negative-space text zone** (soft sky, uncluttered margin, or calm lower third). `kdp_pipeline.py` overlays crisp vector text from `00_prompts/story_text.json` using commercial-safe fonts in `00_SHARED_ASSETS/fonts/` (ReportLab/PDF text layer). This allows instant typo fixes and multi-language editions from the exact same artwork.
- **Gutter, Trim & Barcode Safety:** Keep faces and vector story text **`≥ 0.5"`** from the spine gutter and **`≥ 0.375"`** from outer trim edges. Reserve a clear back-cover barcode box (**`2.0" × 1.2"`**, bottom-right `0.25"` from trim edge).

---

## 3. Windows PC ↔ Google Drive ↔ Colab Pro Bridge Architecture

```mermaid
flowchart LR
  A["Antigravity writes prompt_pack.md + batch_manifest.json (PC)"] --> B["colab_router.py (PC, stdlib only)"]
  B -->|"Copies ref PNGs to Drive/inputs/"| C["Google Drive Sync (G:\\My Drive\\KDP_Bridge\\)"]
  C -->|"Mode A: FastAPI /submit (port 8001) OR Mode B: Direct Drive-Batch"| D["KDP_FLUX3_Server.ipynb (Colab Pro A100)"]
  D -->|"Writes PNG + sidecar metadata"| E["Drive/outputs/images/"]
  E -->|"Drive sync + 60s wait"| F["01_BOOKS/<SLUG>/04_api_generated/images/ + .json sidecar (PC)"]
  F -->|"Human visual review -> copy chosen pages"| G["02_pages_raw/ (PC)"]
  G -->|"kdp_pipeline.py: 300 DPI + trim + 0.125 in bleed + spine"| H["03_final_export/ (Interior PDF + Wrap Cover PDF)"]
  H -->|"qa_gate.py + check_publish_ready.py"| I["Amazon KDP Upload (Web, manual + AI disclosure)"]
```

### 3.1 Zero-Dependency Windows Client (`scripts/colab_router.py`)
- Uses **Python 3 standard library only** (`urllib.request`, `http.client`, `json`, `shutil`, `pathlib`, `subprocess`, `argparse`).
- Reads `GDRIVE_BRIDGE_DIR` and `COLAB_API_TOKEN` from OS env or `.env` (via minimal stdlib parser). **Never** prints or logs `COLAB_API_TOKEN`.
- Discovers `base_url` automatically from `{GDRIVE_BRIDGE_DIR}\endpoint_image.json`.
- CLI modes:
  - `--check --type image` -> `GET {base_url}/health`
  - `--type image --episode/--book <SLUG> --clip/--page <NAME> --seed 42 --steps 16 --width W --height H --ref-image <png> ... --prompt "<prose>"` -> **dry-run by default**
  - Add `--confirm` -> submits job, polls status every `2s` (timeout `1800s`), waits up to `60s` for Drive sync, copies PNG to `04_api_generated/images/`, probes dimensions with local inspection, verifies `used_refs` + dimensions (**hard STOP exit 1 on mismatch**), writes redacted sidecar `<output>.json`, logs `$0.00` run to `memory-bank/api_spend_log.json`, and prints `--shutdown` reminder.
  - `--shutdown --type image` -> `POST {base_url}/shutdown`

### 3.2 FastAPI Server Contract (Colab Cell 4, Port `8001`)
All routes protected by `Authorization: Bearer <COLAB_API_TOKEN>` verified with `secrets.compare_digest`:

| Method & Path | Purpose | Key Response Fields |
| :--- | :--- | :--- |
| `GET /health` | Liveness + reproducibility telemetry | `status`, `version`, `model`, `model_revision`, `gpu`, `active_jobs`, `default_size`, `steps_range`, `package_versions` |
| `POST /submit` (`202`) | Queue async FLUX 3 job (`JOB_LOCK` + `GPU_LOCK`) | `job_id`, `status: "queued"` |
| `GET /status/{job_id}` | Poll job state (every `2s`) | `status`, `output_filename`, `drive_relative_path`, `used_refs`, `final_caption`, `steps`, `seed`, `actual_width`, `actual_height`, `error`, timestamps |
| `POST /shutdown` | Safe CU protection | Deletes `endpoint_image.json`, calls `google.colab.runtime.unassign()` after `2s` |

### 3.3 Mandatory v2.1 Hardening Features to Preserve
1. **Strict 60s Drive Ref Sync Wait (`_wait_for_drive_ref`):** For every requested reference filename in `INPUT_REFS_DIR`, poll until it exists with non-zero size AND passes **2 consecutive stable size checks**. Raise `FileNotFoundError` on timeout — **never silently skip a missing reference**.
2. **Safe `cloudflared` Logging:** Redirect `stdout` and `stderr` to `/content/cloudflared_flux3.log` (`subprocess.Popen(..., stdout=tunnel_log_file, stderr=subprocess.STDOUT)`). Never leave a `PIPE` unread (prevents buffer stalls).
3. **Output Sidecar JSON (`<output>.json`):** Record `timestamp`, redacted `command`, `book`/`episode`, `page`/`clip`, `job_id`, `requested` params (`width`, `height`, `steps`, `seed`, `ref_images`, `prompt`), `actual` probed values (`width`, `height`, `used_refs`, `final_caption`, `server_status`), `verification_passed`, and `mismatches[]`.
4. **Hard Verification Gate:** If probed `width`/`height` or server `used_refs` do not match the request, print mismatches and exit `1`.

### 3.4 Critical KDP Upgrade — Direct Drive-Batch Queue Mode (Eliminates Tunnel Drops)
- **Empirical finding (`2026-12-22`):** Cloudflare quick tunnels (`*.trycloudflare.com`) dropped mid-session with **HTTP 530 / DNS `NXDOMAIN`**. Running remaining jobs directly inside a Colab cell writing straight to Google Drive completed reliably with **zero tunnel dependency**.
- **Design for `KDP_FLUX3_Server.ipynb`:** Support **both** modes in one notebook:
  - **Mode A (Interactive FastAPI Cell):** Best for single character master creation, cover tests, and 2-seed style calibration via `scripts/colab_router.py`.
  - **Mode B (Direct Drive-Batch Queue Cell — Recommended for Full Books):**
    1. Windows PC writes `batch_manifest.json` (array of `{page_id, prompt, width, height, steps, seed, ref_images[]}`) and copies needed ref PNGs into `Drive/inputs/`.
    2. User runs the Drive-Batch cell on Colab Pro A100.
    3. Cell iterates through `batch_manifest.json`:
       - **Resumable:** Skips any `page_id` whose target PNG + `.json` sidecar already exists in `Drive/outputs/images/` (so Colab disconnects never waste already-generated CU).
       - **Strict refs:** Uses `_wait_for_drive_ref()` for every ref.
       - Saves PNG + sidecar JSON (`used_refs`, `final_caption`, `seed`, `steps`, `actual_width`, `actual_height`) directly to `Drive/outputs/images/`.
    4. Optional flag `AUTO_SHUTDOWN_ON_COMPLETE = True`: calls `google.colab.runtime.unassign()` automatically when the batch finishes so A100 Compute Units stop burning immediately.

---

## 4. Budget Guard, Approval Gates & Secrets Hygiene

### 4.1 Unified Single Source of Truth (`scripts/budget.py`, stdlib-only)
- `DEFAULT_MAX_COST_USD = 2.00` (hard per-run cap)
- `ACTIVE_CREDIT_SLICE_USD = 10.00` (protects the user's `$100` Google Cloud / Gemini API credits via an active `$10` slice)
- `NANO_BANANA_3_USD_BY_SIZE = {"1K": 0.0336, "2K": 0.0504, "4K": 0.113, "8K": 0.3402}` (pricing date `2026-12-21`)
- `check_and_confirm_paid_spend()` enforces 4 gates in strict order:
  1. **Dry-run by default:** Without `--confirm` (or if `--dry-run` is set), prints ASCII cost quote table and exits `0` (`$0.00` spent).
  2. **Per-run cap:** Blocks if `est_usd > --max-cost`.
  3. **Slice cap:** Blocks if `cumulative_spend + est_usd > credit_slice_usd` (read from `memory-bank/api_spend_log.json`).
  4. **Explicit typed `YES`:** Prompts interactively and requires exact `YES` before importing `google.genai` or sending any API request.

### 4.2 Spend Ledger Schema (`memory-bank/api_spend_log.json`)
```json
{
  "credit_slice_usd": 10.0,
  "total_spent_usd": 0.0,
  "calls": [
    {
      "timestamp": "2026-12-24T12:00:00Z",
      "book": "BOOK01_example_slug",
      "media_type": "image",
      "model": "flux3-image-klein-colab-a100",
      "provider": "colab_pro_gdrive_bridge_a100",
      "item": "page_01_s42",
      "count": 1,
      "est_usd": 0.0,
      "est_colab_cu": "~0.02-0.08",
      "resolution": "1024x1280",
      "steps": 16,
      "seed": 42,
      "job_id": "...",
      "outputs": ["01_BOOKS/BOOK01_example_slug/04_api_generated/images/...png"],
      "verification_passed": true
    }
  ]
}
```
*(Paid Nano Banana 3 entries record exact `est_usd`, `resolution`, `aspect`, `count`, and update `total_spent_usd`.)*

### 4.3 Secrets Hygiene
- `.env` is **gitignored** and excluded in `.geminiignore`. Only `.env.example` (empty keys) is committed.
- **Required `.env` variables (Windows PC):** `GEMINI_API_KEY`, `GDRIVE_BRIDGE_DIR`, `COLAB_API_TOKEN`.
- **Required Colab Secrets (Notebook access ON):** `COLAB_API_TOKEN` (must match `.env`) and `HF_TOKEN` (for gated `black-forest-labs/flux-3-image-klein`).
- Every router error message, stdout line, and sidecar JSON MUST pass through `redact_secret(text, token)`.

### 4.4 Colab CU Protection Rule
1. Default to `--dry-run` on `colab_router.py`.
2. Show quote + planned page/ref list and wait for user approval before `--confirm`.
3. After **every** Colab batch (whether Mode A FastAPI or Mode B Drive-Batch), explicitly remind/trigger `--shutdown` (`runtime.unassign()`) so A100 (~9.59 CU/hr) stops billing immediately.

---

## 5. End-to-End Production Workflow for Amazon KDP (Phases 0–6)

| Phase | Owner | Deliverable / Action | Gate / Rule |
| :--- | :--- | :--- | :--- |
| **Phase 0: Engine Selector** | `book-director` + `budget-auditor` | Present KDP Engine Recommendation Table (Cover vs Interior vs Character Masters vs A+ Content) | **STOP** — Wait for explicit user approval |
| **Phase 1: Book Spec & Prompt Pack** | `book-director` + `prompt-director` + `continuity-bible-keeper` | Create `00_prompts/book_spec.json` (trim size, bleed, page count, paper type, spine width) & `00_prompts/prompt_pack.md` (locked style/character traits, page-by-page prose prompts, KDP metadata draft) | Check style traits repeated verbatim; zero `[bbox]` arrays for FLUX 3 `pup` |
| **Phase 2: Master & Style Lock** | User + `colab_router.py` (Mode A) or Free AI Studio UI | Generate character masters + **2 seeds (`42` and `108`)** of a representative hero/sample page | **Visual Review Gate:** Pick winning seed/style before batching 24–50+ pages |
| **Phase 3: Full Book Batch** | FLUX 3 A100 (**Mode B Drive-Batch** for interiors) + Nano Banana 3 (Free UI / gated API for cover & text) | Generate all interior pages + front/back cover + optional A+ Content -> `04_api_generated/images/` (or `01_refs/` for free UI) | Verify all sidecar `.json` files + **immediate Colab A100 shutdown (`runtime.unassign()`)** |
| **Phase 4: Print Assembly & Blocking QA** | `print-layout-engineer` (`kdp_pipeline.py` + `qa_gate.py`) | Copy approved pages to `02_pages_raw/`; upscale if needed; assemble print-ready Interior PDF & Wrap Cover PDF in `03_final_export/` | **Blocking `qa_gate.py` checks** (see details below) -> writes `qa_report.json` with `"human_approved": null` |
| **Phase 5: KDP Compliance Gate** | `kdp-compliance-auditor` (`check_publish_ready.py`) | Validate `publish_checklist.json` + `qa_report.json` | Requires `qa_gate PASS`, **`human_approved: true`**, AI disclosure & license checks (see below) |
| **Phase 6: Memory Refresh** | `update-memory` | Update `KDP_MAP.md`, `memory-bank/active_context.md`, `memory-bank/characters_registry.md` | Keep `KDP_MAP.md` < 100 lines; record exact spend & next step |

### 5.1 Phase 4 Blocking Print QA Gate (`scripts/qa_gate.py` — Local, `$0`)
Adapt the `YT_Shorts_Studio` `qa_gate.py` pattern (stdlib + local image/PDF tools only, **no non-commercial ML weights**):
- **Effective DPI:** Verify every placed interior & cover image meets **≥ 300 DPI** at its physical print inches.
- **Exact Trim + Bleed Dimensions:**
  - If bleed enabled: PDF page size = `(trim_width + 0.125") × (trim_height + 0.25")` (outside bleed 0.125" on top, bottom, and outer edge).
  - If no bleed: PDF page size = `trim_width × trim_height`.
- **Wrap Cover Dimensions & Spine Math:**
  - Calculate spine width strictly from KDP formula using `page_count` and exact paper type (white / cream / standard color / premium color — store multipliers in `kdp_pipeline.py` config and verify against current KDP Cover Calculator).
  - Total wrap cover width = `0.125" + trim_width + spine_width + trim_width + 0.125"`.
  - Total wrap cover height = `0.125" + trim_height + 0.125"`.
- **Safe Margins & Gutter:** Check critical art/text stays inside KDP safe zones (no clipping on trim/gutter/barcode area) and verify the back-cover barcode box (`2.0" × 1.2"`, bottom-right `0.25"` from trim) is clear on **both** tracks.
- **Track-Specific Blocking Checks:**
  - **Coloring Books (`--track coloring_book`):** Validate the alternating odd-art / even-backing page layout (so intentional blank/backing even pages are **NOT** falsely flagged as blank-page errors); flag excessive gray midtone smudges on line-art pages; enforce `≥ 0.5"` inner coloring margin near the gutter.
  - **Children's Storybooks (`--track childrens_storybook`):** Enforce **no spine text when `page_count < 79`**; verify vector text bounding boxes from `story_text.json` stay strictly inside safe margins (`≥ 0.5"` gutter, `≥ 0.375"` outer trim) with zero clipping; confirm `page_count ≥ 24`.
- **Integrity Checks:** Verify PDF page count matches `book_spec.json` (and meets KDP min/max for chosen binding/paper), zero corrupt/unreadable/unintentionally blank pages.
- **Human Review Output:** Write `03_final_export/qa_report.json` with **`"human_approved": null`** (never auto-approve!) and export preview PNG thumbnails (cover + sample spread + first/last page) for visual inspection. Exit `0` on PASS, `1` on FAIL.

### 5.2 Phase 5 Blocking KDP Compliance Validator (`scripts/check_publish_ready.py`)
Adapt the `YT_Shorts_Studio` checklist pattern (`a`–`g` blocking checks):
1. **KDP AI-Generated Content Disclosure:** Flag whether book contains AI-generated images/text (Amazon KDP requires declaring AI-generated vs AI-assisted content during upload).
2. **Commercial License Clearance:** Confirm FLUX Kommunity License v1.0 compliance (under `$5M/yr` revenue) and Gemini API / AI Studio terms; confirm every font and stock asset is commercially licensed for print/POD.
3. **IP / Trademark / Likeness Check:** Confirm zero copyrighted characters, trademarks, or unconsented real-person likenesses.
4. **Metadata Completeness:** Title, Subtitle, Author/Pen Name, Description, 7 KDP backend keywords, BISAC/KDP categories, **Reading Age & Grade Range** (mandatory for Children's Storybooks), and optional **back-cover thumbnail preview grid** check (for Coloring Books).
5. **QA Gate & Human Sign-Off:** `qa_report.json` shows `PASS` **AND** user manually flips `"human_approved": true`.

---

## 6. Verified Pitfalls & Lessons Learned (Do NOT Repeat)

These real bugs were caught in `YT_Shorts_Studio`'s `inventory.md` audit and fixed in v2.1. Avoid all of them from Day 1 in the KDP workspace:

| Pitfall Discovered | Fix to Enforce on Day 1 in KDP Studio |
| :--- | :--- |
| Colab notebooks existed only on Google Drive (not in git) | Commit `colab/KDP_FLUX3_Server.ipynb`, `requirements-flux.txt`, and `versions.md` in git. |
| Unpinned `pip install -U` & unpinned HF revisions | Pin exact HF revision (`3b767ff9b5261d71645e2ec49d87d298d955238d`) and exact `requirements-flux.txt` versions. |
| FLUX server silently skipped missing Drive refs (`if p.exists()`) | Always use `_wait_for_drive_ref()` (60s wait, 2 stable size checks) and raise on missing ref. |
| FLUX server didn't report `used_refs` or expanded `pup` prompt | Return `used_refs`, `final_caption`, `steps`, `seed`, `actual_width`, `actual_height` from `/status/{id}` and save sidecar `.json`. |
| Unread `cloudflared` stdout `PIPE` risked stalling tunnel | Always redirect `cloudflared` output to `/content/cloudflared_flux3.log`. |
| `trycloudflare.com` quick tunnel dropped mid-session (HTTP 530 / DNS `NXDOMAIN`) | Use **Direct Drive-Batch Queue Mode** (Mode B) for 20–50+ page book batches; reserve FastAPI tunnel for small interactive tests. |
| Single flat price hardcoded for all Nano Banana 3 resolutions | Use `scripts/budget.py` per-size map (`1K`/`2K`/`4K`/`8K`) as the single source of truth. |
| Paid script lacked interactive typed `YES` gate / used mismatched flags | Always route through `budget.check_and_confirm_paid_spend()` (`--dry-run` default, `--max-cost`, `$10` slice, `--confirm` + typed `YES`). |
| Folder naming mismatch (`03_export/` vs `03_final_export/`) broke `.geminiignore` | Lock folder names in ONE place (`kdp_pipeline.py`) and match `.geminiignore`, rules, and skills verbatim. |
| Pre-generation audits falsely marked "PASS" without checking outputs | Never mark QA/compliance PASS before inspecting actual generated files (`qa_gate.py` reads real PDFs/PNGs + writes `"human_approved": null`). |
| Router logged requested params instead of actual probed output | Always probe generated files locally and log BOTH `requested` and `actual` fields in sidecar JSON and ledger. |
| Mixing incompatible `transformers` versions across models | Never share one Colab Python environment between FLUX 3 (`transformers==5.27.1`) and models needing older `transformers`. |
| Unverified ad-hoc manual commands | Put every repeatable step (scaffold, batch manifest, PDF build, cover math, QA check) in versioned Python scripts under `scripts/`. |

---

## 7. Quick-Start Instructions for the Receiving Antigravity Agent

Follow this exact sequence when the user opens the new Amazon KDP workspace with this blueprint:

1. **Ask 3 Short Launch Questions for Book #1 FIRST (the two supported tracks are already locked: `Coloring Books` and `Children's Storybooks`):**
   - **Q1 — Book #1 track & theme:** Is Book #1 a **Coloring Book** or a **Children's Storybook**, and what is the theme and target age group?
   - **Q2 — Exact trim & page count:** Which trim size (`8.5" × 11"` vs `8.5" × 8.5"`), bleed preference, and target page count?
   - **Q3 — Language & series continuity:** Target publishing language (e.g., English US/UK) and whether Book #1 starts a recurring series/character cast?
2. **After the user answers, scaffold the workspace cleanly:**
   - Folder tree from **Section 1** (ensure `.geminiignore` matches `01_BOOKS/*/03_final_export/` and `04_api_generated/`).
   - `.env.example`, `.gitignore`, `requirements.txt`, `AGENTS.md`, `KDP_MAP.md`, `memory-bank/` (`active_context.md`, `characters_registry.md`, empty `api_spend_log.json` with `credit_slice_usd: 10.0`).
   - `.agents/rules/01..04`, `.agents/agents/*`, `.agents/skills/*`.
   - `scripts/budget.py`, `scripts/colab_router.py`, `scripts/generate_refs_api.py` (with KDP-appropriate aspect ratios verified against live Gemini API docs), `scripts/kdp_pipeline.py` & `scripts/qa_gate.py` (**implementing both `--track coloring_book` and `--track childrens_storybook` modes cleanly from Day 1**), and `scripts/check_publish_ready.py`.
   - `colab/KDP_FLUX3_Server.ipynb` (A100 VRAM-aware + Mode A FastAPI + Mode B Direct Drive-Batch Queue), `colab/requirements-flux.txt`, `colab/versions.md`.
   - `tests/` for budget gate, router verification, and KDP bleed/spine/QA math (covering both tracks).
3. **One-time manual user setup to remind them of:**
   - Fill local `.env` with `GEMINI_API_KEY`, `GDRIVE_BRIDGE_DIR` (e.g., `G:\My Drive\KDP_Bridge`), and `COLAB_API_TOKEN`.
   - Accept HF terms once at `https://huggingface.co/black-forest-labs/flux-3-image-klein` and create `HF_TOKEN`.
   - Add Colab Secrets `COLAB_API_TOKEN` + `HF_TOKEN` with **Notebook access ON** in `KDP_FLUX3_Server.ipynb`.
4. **Hard safety reminder:** Never execute paid Gemini API calls or Colab jobs without running `--dry-run` first and receiving explicit user approval.
