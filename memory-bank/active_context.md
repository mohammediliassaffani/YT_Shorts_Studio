# Active Context

- **Last Updated:** 2026-12-22
- **Current Episode:** `TEST01_three_friends_street` (Realistic/Cinematic live-action — 3 Moroccan friends Karim, Salma & Youssef walking down a golden-hour sunlit boulevard, Moroccan Darija coffee banter)
- **Current Stage:** `EXPORTED_V2` — **LTX-2.5 v2.0 Full-Length Run Complete (`241f + 121f` verified)!** Colab A100 auto-shut down cleanly (`status: shutting_down`).
- **Final v2 Deliverables (`01_EPISODES/TEST01_three_friends_street/`):**
  - Final Short v2: `03_final_export/TEST01_three_friends_street_final_v2.mp4` (`1080x1920`, `h264_nvenc`, `yuv420p`, `24 fps`, `nb_frames=361`, **`15.10s`**, measured **`-14.0 LUFS` integrated**, **`-1.0 dBFS` true peak**, zero black frames, dual Darija/English ASS captions, metadata stripped; note: opening `0–1s` measured `-66.4 dB` and first caption starts at `2.65s`, to be fixed in Tasks 5–6)
  - Hook Strip v2: `03_final_export/first3s_hook_strip_v2.png`
  - Raw Clips (`02_raw_clips/`): `01_banter_walk.mp4` (`241f`, `10.04s`), `02_laugh_punchline.mp4` (`121f`, `5.04s`)
- **Verified LTX-2.5 v2.0 Telemetry:**
  - `01_banter_walk`: `used_ref_image='...clip1_start_s108_224e73.png'`, `actual_num_frames=241`
  - `02_laugh_punchline`: `used_ref_image='...clip1_last_frame.png'`, `actual_num_frames=121`
- **Upload Reminder:** **REQUIRED** — toggle YouTube **"Altered or synthetic content: YES"** (photorealistic synthetic real humans).
- **Budget Spent from $100 API Credits:** `$0.00`
- **Next Step:** Task 4 — make `colab_router.py` strict (`ffprobe` actual frames, non-zero exit on mismatch, `8n+1`/div-64 validation, `--ref-strength`, `--frame-rate`, image default `864x1536`, save exact command JSON, unit tests).
