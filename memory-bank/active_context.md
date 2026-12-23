# Active Context

- **Last Updated:** 2026-12-23
- **Current Episode:** `TEST09_diag_english` (Task 9 English diagnostic — Realistic/Cinematic, Karim solo kitchen + Karim & Salma street, winning pair `clip1_kitchen_s108` + `clip2_street_s7`)
- **Current Stage:** `QA_PASSED_DIAGNOSTIC` — **LTX-2.5 v2.1 A100 Run Verified (`6/6` clips, `121f` each, English 6/6 clear, `qa_gate.py` 9/9 PASS)!** Colab A100 auto-shut down cleanly (`runtime.unassign()`).
- **TEST09 Deliverables (`01_EPISODES/TEST09_diag_english/`):**
  - Final Short: `03_final_export/TEST09_diag_english_final.mp4` (`1080x1920`, `h264_nvenc`, `yuv420p`, `24 fps`, `191f` / `7.958s`, `-13.6 LUFS`, `-3.3 dBFS`, opening `-22.2 dB`, speech onset `0.457s`, `qa_gate.py` 9/9 PASS, `human_approved: null`)
  - Reels Copy: `03_final_export/TEST09_diag_english_final_reels.mp4` (`13.59 MB`, AAC `125.6 kbps`)
  - Report: `diagnostic_results.md`, `03_final_export/qa_report.json`
- **Previous Baseline:** `TEST01_three_friends_street` originals untouched (`EXPORTED_V2`); Task 5 rebuild passed `qa_gate.py`.
- **Upload Reminder:** **REQUIRED** — toggle **"Altered or synthetic content: YES"** on YouTube, Instagram, Facebook & TikTok for `realistic`.
- **Budget Spent from $100 API Credits:** `$0.00`
- **Next Step:** Tasks 0–9 & 11 complete on `pipeline-fix` (Task 10 A2Vid optional since English passed 6/6). Ready for first real 15–20s English pilot Short (or optional Task 12 WSL2 Colab CLI / merge `pipeline-fix` to `main`).
