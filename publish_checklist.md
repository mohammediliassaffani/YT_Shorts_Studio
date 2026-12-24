# Pre-Publish Compliance Checklist (Task 11)

Safe, monetizable publishing checklist for **all 4 target platforms**:
**YouTube Shorts**, **Instagram Reels**, **Facebook Reels**, and **TikTok**.

> **Workflow Rule:** Upload manually at first. Never publish an episode until:
> 1. `scripts/qa_gate.py` returns **`PASS`** (all 9 blocking checks),
> 2. `qa_report.json` has `"human_approved": true` (owner watched without captions and verified traits/audio/lip-sync), and
> 3. `scripts/check_publish_ready.py` exits **`0`** (`READY_TO_PUBLISH`).

---

## Mandatory 7 Checks (`a`–`g`) — Any Empty Field = `BLOCK`

### (a) Audience
- **Default:** `not_made_for_kids` (general audience — preserves comments, personalized ads, and high RPM).
- If any other value is chosen (e.g., `made_for_kids`), provide a non-empty written `audience_reason`.

### (b) AI Disclosure Label (All 4 Platforms + LTX License `[O10]`)
- **Platform Realism Checkboxes:**
  - **`realistic` preset:** AI / Altered or synthetic content label **`YES` (`true`) is mandatory on ALL 4 platforms**:
    - `youtube_shorts`: `true` (*"Altered or synthetic content" = Yes*)
    - `instagram_reels`: `true` (*"AI info" label = On*)
    - `facebook_reels`: `true` (*"AI info" label = On*)
    - `tiktok`: `true` (*"AI-generated content" toggle = On*)
  - **`anime` / `3d` presets:** Record an explicit boolean (`true`/`false`) for all 4 platforms plus a non-empty `ai_label_reason` (typically `false` for fully stylized non-realistic animation unless depicting realistic people/events or realistic synthetic voice).
- **LTX-2.x License Written Disclosure (`[O10]` — REQUIRED FOR ALL STYLES, including `3d`/`anime`):**
  - Even when platform realism checkboxes are `false`, the LTX-2.x Community License forbids presenting generated content *"without clearly disclosing that it is machine generated"*.
  - Set `written_ai_disclosure_in_bio_and_desc: true` and include a clear written line (e.g., `"Animated with AI tools."`) in **every video description and channel bio**.
- **Future API Upload Fields (when automated later):**
  - **YouTube Data API `videos.insert`:** set `privacyStatus: "private"`, `selfDeclaredMadeForKids: false`, and `containsSyntheticMedia: true` (for `realistic`).
  - **Instagram Graph API:** require a professional account, set `media_type="REELS"`, and `is_ai_generated=true` (for `realistic`). Upload the `*_reels.mp4` copy (`128 kbps` AAC, `-use_editlist 0`) and double-check lip-sync before publishing.
  - **Facebook Reels & TikTok:** keep the platform AI-generated content label enabled for `realistic`.

### (c) Story Distinctness (Anti-Slop / Inauthentic Content Protection)
- Provide **one concrete sentence** (`story_distinctness_note`, >= 15 characters) stating how this episode's story, hook, or structure differs from the **last 5 episodes** in `STUDIO_MAP.md`.
- Protects against YouTube's **July 15, 2025 / July 13, 2026 Inauthentic Content** rules (no repetitive templates or stitched unrelated AI clips).

### (d) Likeness & Voice Consent
- Set `no_unconsented_likeness_or_voice: true`.
- Confirm zero real person's face or voice appears without documented consent.

### (e) Sound & Music Licenses
- List **every** audio source (dialogue, ambience, SFX, music) in `audio_licenses` as `{ "source": "...", "license": "...", "ai_music": false }`.
  - Example native LTX-2.5 dialogue: `LTX-2.x Community License (<$10M ARR)`.
  - Avoid commercial/licensed music so 100% of Shorts ad revenue stays in the **YouTube Creator Pool** (avoiding the ~50% music-licensing carve-out before the 45% creator payout).
- **Dec 4, 2026 Payout Rule:** Fully AI-generated music (`ai_music: true`) is **excluded from YouTube Premium / Music subscription payouts** (ad revenue continues).

### (f) QA Gate & Human Approval
- `03_final_export/qa_report.json` must exist with:
  - `"overall_status": "PASS"`
  - `"human_approved": true`

### (g) AI Provenance Marks Kept
- Set `ai_provenance_preserved: true`.
- Do not intentionally strip **C2PA / SynthID** provenance where present (note: **Nano Banana 3** embeds C2PA + SynthID metadata, which may automatically trigger a non-removable AI label on YouTube and other platforms).

---

## Morocco Residency, Platform Availability & Tax Notes
- **TikTok Creator Rewards (`>60s`) & Instagram Reels Bonuses:** Not open to creators based in Morocco (Creator Rewards covers 8 countries; Canada & Australia are also excluded). Publish the same crisp **`20–30s`** cut across all 4 platforms — do not stretch TikTok to 61s solely for rewards.
- **Facebook Content Monetization (CMP):** Invite-only (Morocco reported as listed; reels >= 10s, views >= 5s).
- **YouTube AdSense US Tax Treaty (W-8BEN):** Complete the **W-8BEN** tax form in AdSense — under the **US–Morocco Tax Treaty (Article 12)**, royalty withholding on US viewer earnings is capped at **10%** (instead of 30%).
- **Geo-Targeting Hygiene:** Set video language to **`English (United States)`** and keep **Auto-Dubbing OFF** on both YouTube and Instagram so distribution stays concentrated in Tier-1 markets (US/UK/CA/AU).

## Key Calendar Reminder (YouTube YPP)
- **February 1, 2027:** Shorts ad pool payouts require **10 million trailing 90-day Shorts views** (20 million for new YPP entrants).
- **January 31, 2027:** Deadline to accept updated YouTube Studio Partner Program terms.

---

## Per-Episode File: `03_final_export/publish_checklist.json`

```json
{
  "episode": "<EP_NAME>",
  "style_preset": "realistic",
  "audience": "not_made_for_kids",
  "audience_reason": "",
  "ai_labels": {
    "youtube_shorts": true,
    "instagram_reels": true,
    "facebook_reels": true,
    "tiktok": true
  },
  "written_ai_disclosure_in_bio_and_desc": true,
  "ai_label_reason": "Photorealistic synthetic humans generated with FLUX 3 Image Klein and LTX-2.5.",
  "story_distinctness_note": "Distinct single-location comedy twist about misplacing keys compared with the previous five episodes.",
  "no_unconsented_likeness_or_voice": true,
  "audio_licenses": [
    {
      "source": "LTX-2.5 native English dialogue and room tone",
      "license": "LTX-2.x Community License (<$10M ARR)",
      "ai_music": false
    }
  ],
  "ai_provenance_preserved": true
}
```

## CLI Usage (`$0.00`, Stdlib Only)

```powershell
# 1. Create a blank template for an episode (never overwrites an existing file):
.\.venv\Scripts\python.exe scripts\check_publish_ready.py --episode <EP_NAME> --init-template

# 2. Validate before uploading (exits 0 only when READY_TO_PUBLISH, else exits 1):
.\.venv\Scripts\python.exe scripts\check_publish_ready.py --episode <EP_NAME>
```
