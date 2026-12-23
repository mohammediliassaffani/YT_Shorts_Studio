# TEST09_diag_english — Diagnostic Results (Task 9 / Section 6)

- **Date:** 2026-12-23
- **Style Preset:** `realistic` (`ai_label: true`, `negative_prompt: null`)
- **Engine & Pinned Baseline:** `LTX-2.5 v2.1` (`Lightricks/LTX-2` commit `c3a7efb18256cba2d76cc32f5b47811d7c9ad642`, `Lightricks/LTX-2.5` weights `69ecadd4932572caf956135d41cbcdbd697aa442`, conv video VAE) on `NVIDIA A100-SXM4-40GB`
- **Winning Pair:** `clip1_kitchen_s108` (`seed=108`) + `clip2_street_s7` (`seed=7`), hard cut join
- **Final Export:** `03_final_export/TEST09_diag_english_final.mp4` (`1080x1920`, `24 fps`, `h264`/`yuv420p`, `191 frames`, `7.958s`, `13.02 MB`, `13.52 Mbps`)
- **Reels Copy:** `03_final_export/TEST09_diag_english_final_reels.mp4` (`13,587,152 B`, AAC `125.6 kbps`)
- **QA Gate Status:** **`PASS` (9/9 blocking checks)** — `03_final_export/qa_report.json` (`human_approved: null` pending owner final sign-off)
- **GCP API Cost:** `$0.00` (Colab Pro A100 Compute Units only; A100 auto-shutdown ran via `runtime.unassign()`)

## Section 6 Diagnostic Table

| Check | Pass Criteria | Measured / Observed Result | Status |
| :--- | :--- | :--- | :---: |
| **Traits kept** | Every trait correct at start, mid & end | Verified across all 6 clips (`contact_sheet_task9_clips.png` + full video playback): Karim keeps curly dark hair, trimmed beard, unzipped olive green bomber, white t-shirt, dark jeans; Salma keeps wavy hair, chunky mustard knit sweater, tan-brown leather crossbody bag | **PASS** |
| **A matches between clips** | Karim looks consistent across Clip 1 & Clip 2 | Yes — same face, hair, beard, and wardrobe between `clip1_kitchen` and `clip2_street` | **PASS** |
| **English understood** | Both lines heard clearly in >= 2/3 seeds | **6/6 seeds (3/3 Clip 1, 3/3 Clip 2)** crystal clear English with zero garbling: *"Wait... where did my keys go?"* and *"Oh come on, you left them right in the door!"* | **PASS** |
| **Lip-sync** | >= 4/5 in >= 2/3 seeds | **5/5** on `clip1_kitchen_s108`, `clip1_kitchen_s7`, `clip2_street_s7`; ~4.5/5 on `clip1_kitchen_s42`, `clip2_street_s42`, `clip2_street_s108` | **PASS** |
| **Right speaker (Clip 2)** | Only Salma's mouth moves; Karim stays silent | **PASS on `s7` and `s108`** (Karim completely silent, natural eye/head reaction); minor lip-parting reaction on `s42` | **PASS** |
| **Actual frames** | `121` actual frames (`ffprobe`) | `121` frames (`576x1024`, `24/1`, `5.04s`, `aac/48000/2ch`) on **6/6 clips** | **PASS** |
| **Sound & QA gate** | `qa_gate.py` PASS | **9/9 PASS**: `-13.6 LUFS`, `-3.3 dBFS` true peak, opening `0–1s` **`-22.2 dB`**, speech onset **`0.457s`**, 0 black/frozen segments, safe-zone ASS captions | **PASS** |

## Per-Seed Notes

- **Clip 1 — Karim solo in kitchen (`"Wait... where did my keys go?"`):**
  - `s42` (`1,440,763 B`, onset `1.896s`): Clear English, good expression, tugs lower sides of bomber jacket rather than putting hands in pockets.
  - **`s108` (`1,531,516 B`, onset `1.456s`) — WINNER:** Most natural acting — smooth hand movement into pockets, raised puzzled eyebrows, clean natural voice & crisp lip-sync, slightly calmer head framing.
  - `s7` (`1,405,473 B`, onset `1.304s`): Very strong runner-up, slightly more intense worried expression, great clarity.
- **Clip 2 — Karim & Salma on street (ONLY Salma speaks: `"Oh come on, you left them right in the door!"`):**
  - `s42` (`2,448,650 B`, onset `1.124s`): Good teasing delivery from Salma, though Karim's mouth parts briefly around `2.5–3.5s` in reaction.
  - `s108` (`2,731,605 B`, onset `1.351s`): Clean speaker separation (Karim silent), Salma speaks slightly toward camera with quick hand gesture.
  - **`s7` (`2,608,629 B`, onset `1.300s`) — WINNER:** Best natural eye-line & chemistry — Salma turns directly toward Karim while teasing him, Karim keeps his mouth 100% closed with a funny sheepish glance at the end.

## Storytelling Note (Owner Feedback)
- Because Section 6 intentionally tests **two different locations** (Kitchen → Street) in 2 clips to verify cross-location face consistency, the cut jumps abruptly in narrative context.
- For **real YouTube Shorts episodes**, either keep a single location (`241f + 121f` continuous shot) or add a bridging beat/establishing shot so the story flows smoothly.

## Tunnel Note
- Cloudflare quick tunnels (`trycloudflare.com`) dropped mid-session with HTTP 530 / DNS `NXDOMAIN` after Clip 1 `s42`. Clips 2–6 were generated directly inside a Colab cell writing straight to `YT_Shorts_Bridge/outputs/videos/` with zero tunnel dependency, then verified locally.

## Decision
- **ALL DIAGNOSTIC CHECKS PASS (`9/9 QA Gate`).**
- **Task 10 (A2Vid recorded voice):** **Optional** for English (LTX-2.5 native English passed 6/6). Keep reserved if Darija/custom voice recordings are ever needed.
- **Next:** **Task 11 — Publishing Checklist** (YouTube Shorts, Instagram Reels, Facebook Reels, TikTok), then produce a coherent 15–20s pilot episode.
