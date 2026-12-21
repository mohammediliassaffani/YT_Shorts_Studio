# Active Context

- **Last Updated:** 2026-12-21
- **Current Episode:** `TEST01_three_friends_street` (Realistic/Cinematic live-action — 3 Moroccan friends Karim, Salma & Youssef walking down a golden-hour sunlit boulevard, Moroccan Darija coffee banter)
- **Current Stage:** `EXPORTED` — **All 4 Phases Complete!** Colab L4 & A100 both shut down cleanly (`status: shutting_down`).
- **Final Deliverables (`01_EPISODES/TEST01_three_friends_street/`):**
  - Final Short: `03_final_export/TEST01_three_friends_street_final.mp4` (`1080x1920`, `h264_nvenc`, `yuv420p`, `24 fps`, `10.10s`, `-14.33 LUFS`, `-1.28 dBTP`, zero black/silent frames in 0–3.2s, dual Darija/English ASS captions, metadata stripped)
  - Hook Strip: `03_final_export/first3s_hook_strip.png`
  - Raw Clips (`02_raw_clips/`): `01_banter_walk.mp4` (`5.04s`), `02_laugh_punchline.mp4` (`5.04s`)
- **Finding Noted:** `YT_Shorts_LTX25_Server.ipynb` returned `121 frames` (`5.04s`) for `01_banter_walk` despite `--frames 241` — check server-side frame cap in the Colab notebook before the next `241f` run.
- **Upload Reminder:** **REQUIRED** — toggle YouTube **"Altered or synthetic content: YES"** (photorealistic synthetic real humans).
- **Budget Spent from $100 API Credits:** `$0.00`
