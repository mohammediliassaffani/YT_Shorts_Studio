# YT_Shorts_Studio — Pinned Versions & Environment Manifest

- **Updated:** 2026-12-22 (Task 2 on branch `pipeline-fix`)
- **Rule:** **NEVER share one Python environment between FLUX 3 and LTX-2.5.**
  - FLUX 3 runs with `transformers==5.27.1`.
  - LTX-2.5 requires `transformers>=5.8.0,<5.15`.

## 1. FLUX 3 Image Klein (Colab Pro L4 24GB)

- **Notebook (repo copy):** `colab/YT_Shorts_FLUX3_Server.ipynb` (v2.1; Drive copy: `YT_Shorts_FLUX3_Server_v2.ipynb`)
- **Requirements:** `colab/requirements-flux.txt`
- **Model repo:** `black-forest-labs/flux-3-image-klein`
- **Model revision:** `3b767ff9b5261d71645e2ec49d87d298d955238d` — **Reproduced (2026-12-22, Task 3 L4 run)** *(note companion `flux-3-image-klein-pup` is referenced via `modular_model_index.json`)*
- **Exact Python pins — Reproduced (2026-12-22, Task 3 L4 run via `/health`):**
  - `diffusers==0.43.0`
  - `transformers==5.27.1`
  - `huggingface-hub==2.8.0`
  - `accelerate==1.16.0`
  - `safetensors==0.8.0`
  - `pillow==13.0.0`
  - `fastapi==0.168.1`
  - `uvicorn==0.58.0`
  - `pydantic==2.14.4`
- **Reproduced `pup` note (`diffusers==0.43.0`):** `output=["images", "prompt"]` returns the expanded `pup` prompt using `"the first image"` / `"the second image"` prose (not literal `<ref_image_0>`/`<ref_image_1>` tags).
- **Known harmless warnings (P22):**
  - `datasets 5.0.1` vs `huggingface-hub 2.8.0` pip resolver warning did not break FLUX generation in TEST01.
  - `torchao 0.10.0` disabled warning (`diffusers` wants `>=0.15.0`) did not break FLUX generation in TEST01.

## 2. LTX-2.5 Distilled (Colab Pro A100 High-RAM)

- **Notebook (repo copy):** `colab/YT_Shorts_LTX25_Server.ipynb` (v2.1; Drive copy: `YT_Shorts_LTX25_Server_v2.ipynb`)
- **Code repo:** `https://github.com/Lightricks/LTX-2.git`
- **Code commit:** `c3a7efb18256cba2d76cc32f5b47811d7c9ad642` (`v1.6.3`, 2026-11-24) — **Reproduced (2026-12-22, Task 9 A100 run)**
- **Weights repo:** `Lightricks/LTX-2.5`
- **Weights revision:** `69ecadd4932572caf956135d41cbcdbd697aa442` — **Reproduced (2026-12-22, Task 9 A100 run)**
- **Video VAE choice:** keep `vae/ltx-2.5-video-vae-conv-bf16.safetensors` (convolutional VAE; avoids `natten` and custom PyTorch wheel builds).
- **Exact Python pins — Reproduced (2026-12-22, Task 9 A100 run via `/health` on `NVIDIA A100-SXM4-40GB`):**
  - `torch==2.14.1+cu130`
  - `transformers==5.14.1`
  - `diffusers==0.43.0`
  - `huggingface-hub==1.33.0`
  - `accelerate==1.16.0`
  - `safetensors==0.8.0`
  - `fastapi==0.168.1`
  - `uvicorn==0.58.0`
  - `pydantic==2.14.4`
  - `av==19.1.0`
  - `scipy==1.16.3`
  - `einops==0.8.2`
- **Tunnel note (empirical, 2026-12-22):** Cloudflare quick tunnels (`trycloudflare.com`) dropped mid-session with HTTP 530 / DNS `NXDOMAIN`; running the remaining clips directly in a Colab cell writing straight to `YT_Shorts_Bridge/outputs/videos/` completed reliably with zero tunnel dependency.

## 3. Local Windows 11 PC

- **Python:** `3.14.3` (`.venv` built from `C:\Python314`)
- **FFmpeg:** `9.1-full_build` (`gyan.dev` via `winget`, NVENC `h264_nvenc` / `hevc_nvenc` / `av1_nvenc` available)
- **Node.js:** `v24.14.0`
- **yt-dlp:** installed via `winget`
- **Local Python pins (`requirements.txt`):**
  - `google-genai==3.12.0`
  - `google-auth==2.63.7`
  - `python-dotenv==1.2.4`
  - `requests==2.34.2`
  - `pydantic==2.14.4`
- **Env template:** `.env.example` (variable names only: `GEMINI_API_KEY`, `GDRIVE_BRIDGE_DIR`, `COLAB_API_TOKEN`)

## 4. Tunnel Binary (Both Colab Notebooks)

- **`cloudflared`:** currently downloaded from `https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64` (unpinned until a version pin is verified if needed).
