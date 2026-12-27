# Active Context

- **Last Updated:** 2026-12-24
- **Current Episode:** `EP01_the_fee_meeting` (Format A: Stylized `3d` Office Comedy — **`Surcharge Labs`**, Mara & Doug; bio: `"Inside Surcharge Labs — where every meeting costs extra. Animated with AI tools."`)
- **Current Stage:** `QA_PASSED_V2` — **Cinema Shot/Reverse-Shot v2 Master** built via **Google Flow (`Nano Banana 3` + `Gemini Omni 1.2 Flash`, `$0.00` GCP API)** + `export_short.py` v2 (`1080x1920 @ 24 fps`, `519f` / `21.625s`, `-13.9 LUFS`, `-1.5 dBFS`, opening `-26.6 dB`, speech `0.000s`, continuous CC0 room-tone, speaker-colored pop-in captions, slow zoom on Mara's 4th-wall ending), **`qa_gate.py` 9/9 PASS**, `check_publish_ready.py` **6/7 PASS** (waiting only on owner `human_approved: true`).
- **3D Library Locked:** `char_mara_01`, `char_doug_01`, and `loc_office_conf_01` exported to `00_SHARED_ASSETS/`.
- **Previous Completed Baselines:**
  - `TEST09_diag_english`: `QA_PASSED_DIAGNOSTIC` (`LTX-2.5 v2.1`, English 6/6 clear, `qa_gate.py` 9/9 PASS, `human_approved: null`)
  - `TEST01_three_friends_street`: originals untouched (`EXPORTED_V2`)
- **AI Disclosure Rule (ALL Styles):** Platform realism checkboxes (`true` for `realistic`, `false` for stylized `3d`/`anime`) + **mandatory LTX-2.x written disclosure (`[O10]`)** in every description and channel bio (`"Animated with AI tools."`).
- **Budget Spent from $100 API Credits:** `$0.00`
- **Next Step:** Owner watches `EP01_the_fee_meeting_v2_final.mp4` and approves (`human_approved: true`) -> `check_publish_ready.py` 7/7 `READY_TO_PUBLISH` -> commit cleanly -> ready to upload!
