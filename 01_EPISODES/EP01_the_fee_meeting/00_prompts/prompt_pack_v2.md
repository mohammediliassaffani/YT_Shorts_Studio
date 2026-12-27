# EP01_the_fee_meeting — v2 Cinema Redesign (`Shot / Reverse-Shot`, `3d` Office Comedy)

- **Audit Status:** `PLANNED` *(pre-generation — never `PASS` until `qa_gate.py` measures final MP4)*
- **Why v2?** Fixes all 4 flaws found in v1:
  1. **Zero jump-cuts / stitched look:** Alternates **Camera A (Doug close-up)** ↔ **Camera B (Mara reverse close-up)** across the desk instead of repeating one static standing two-shot.
  2. **Strong `0.0–1.5s` physical hook:** Doug **SLAMS** a bright red rubber stamp onto an invoice right in front of the lens (*THUD!*).
  3. **Zero skipped words:** **1 speaker, 3–9 short words per `4s` clip** (Omni 1.2 Flash never cuts off dialogue).
  4. **Cinema polish in `export_short.py` (`$0`):** Continuous `office_room_tone_cc0.wav` underneath all cuts + speaker-colored pop-in captions (`Primary` yellow-gold Doug, `SpeakerB` ice-cyan Mara, `Punch` vivid red-orange `"FORTY DOLLARS."`) + smooth slow punch-in zoom (`1.0x -> 1.16x`) on Mara's *The Office*-style 4th-wall camera stare!

---

## Step 1 — Generate 2 Reverse-Angle Keyframes (Nano Banana 3, Google Flow UI, `9:16`, `$0`)

Save both into `01_EPISODES/EP01_the_fee_meeting/01_refs/v2/`.
Attach existing refs from `01_refs/` in order: **1 = Office Room**, **2 = Mara**, **3 = Doug**.

### 1. `v2_kf_doug_desk.png` (Camera A — Doug Close-Up + Red Rubber Stamp)
```text
Stylized 3D animated film, soft global illumination, expressive faces, shallow depth of field, cinematic over-the-shoulder close-up from across a pale-wood conference desk, vertical 9:16. Centered slightly right is Doug from the third image (boxy jaw, slicked-back sandy-brown hair with silver temples, thick expressive eyebrows, burgundy knit sweater-vest, light-gray button-down shirt, slightly crooked mustard-gold tie, blank blue lanyard badge with no readable text), seated and leaning eagerly forward over the desk with a wild corporate grin, holding a bright red rubber stamp raised in his right hand above a blank white paper invoice. In the soft blurred bottom-left foreground is the cobalt-blue blazer shoulder and dark-brown bob edge of Mara from the second image. Behind Doug are the warm daylight glass conference room blinds matching the first image. Zero readable text, zero logos.
```

### 2. `v2_kf_mara_desk.png` (Camera B — Mara Reverse Close-Up + White Coffee Mug)
```text
Stylized 3D animated film, soft global illumination, expressive faces, shallow depth of field, cinematic reverse over-the-shoulder close-up from across the same pale-wood conference desk, vertical 9:16. Centered slightly left is Mara from the second image (late 20s, dark-brown chin-length bob with side part, slim matte-black rectangular glasses, tailored cobalt-blue blazer over crisp white blouse), seated and holding a plain white ceramic coffee mug with both hands near her chest, calm dry deadpan expression with slightly half-lidded eyes. In the soft blurred bottom-right foreground is the burgundy sweater-vest shoulder of Doug from the third image. Behind Mara are the muted gray-and-teal acoustic wall panels and ficus plant from the first image. Zero readable text, zero logos.
```

---

## Step 2 — Generate 8 Single-Speaker `4s` Angle-Cut Clips (Google Flow: `Omni 1.2 Flash`, `9:16`, `x1`)

Save all 8 into `01_EPISODES/EP01_the_fee_meeting/02_raw_clips/v2/`.
- **For Camera A (Doug) clips**, attach: **1 = Office Room**, **2 = `v2_kf_doug_desk.png`**, **3 = Doug**.
- **For Camera B (Mara) clips**, attach: **1 = Office Room**, **2 = `v2_kf_mara_desk.png`**, **3 = Mara**.

### Clip 1 — `v2_01_hook_doug.mp4` (`Camera A` — 8 words, PHYSICAL HOOK)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic close-up matching the exact framing of the second image inside the office from the first image, featuring Doug from the third image. Immediately at 0.1s, Doug SLAMS the bright red rubber stamp hard down onto the blank paper invoice on the desk with a sharp audible wooden thud, bounces back up grinning wildly, and speaks fast in an overly enthusiastic American English male voice: "Nobody leaves until we invent a new fee!" Hold briefly on his eager grin. No music, no text, no captions. 100% consistency with all reference images.
```

### Clip 2 — `v2_02_mara_chair.mp4` (`Camera B` — 7 words)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic reverse close-up matching the exact framing of the second image inside the office from the first image, featuring Mara from the third image. Starting at 0.1s, Mara calmly lowers her plain white coffee mug slightly with a tired deadpan blink and speaks in a dry, flat American English female voice: "Doug, we already charge for the chair." Brief 0.6s deadpan stare. No music, no text, no captions. 100% consistency with all reference images.
```

### Clip 3 — `v2_03_doug_bigger.mp4` (`Camera A` — 2 words)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic close-up matching the exact framing of the second image inside the office from the first image, featuring Doug from the third image. Doug's eyes go hilariously wide with a manic corporate grin as he leans slightly closer to the camera and says energetically at 0.2s in an American English male voice: "Think bigger!" Hold excited wide grin for 1.2s. No music, no text, no captions. 100% consistency with all reference images.
```

### Clip 4 — `v2_04_mara_idea.mp4` (`Camera B` — 6 words)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic reverse close-up matching the exact framing of the second image inside the office from the first image, featuring Mara from the third image. Mara slowly raises one eyebrow behind her matte-black glasses and asks dryly at 0.15s in a calm, skeptical American English female voice: "A fee for asking about fees?" Hold eyebrow raise for 0.8s. No music, no text, no captions. 100% consistency with all reference images.
```

### Clip 5 — `v2_05_doug_promoted.mp4` (`Camera A` — 3 words)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic close-up matching the exact framing of the second image inside the office from the first image, featuring Doug from the third image. At 0.1s, Doug slaps his open palm excitedly on the desk, points toward Mara, beams with ecstatic pride, and shouts cheerfully in an American English male voice: "Genius! You're promoted!" Hold proud beaming smile for 1.0s. No music, no text, no captions. 100% consistency with all reference images.
```

### Clip 6 — `v2_06_mara_raise.mp4` (`Camera B` — 6 words)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic reverse close-up matching the exact framing of the second image inside the office from the first image, featuring Mara from the third image. Mara's eyebrows lift with a sudden spark of genuine hope as she leans slightly forward and asks happily at 0.15s in an American English female voice: "Great! How much is the raise?" Hold hopeful smile for 0.7s. No music, no text, no captions. 100% consistency with all reference images.
```

### Clip 7 — `v2_07_doug_forty.mp4` (`Camera A` — 6 words)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic close-up matching the exact framing of the second image inside the office from the first image, featuring Doug from the third image. Doug freezes into a warm, unblinking, eerily polite corporate smile and says calmly at 0.15s in a smooth American English male voice: "That's a fee question. Forty dollars." Hold warm unblinking smile for 0.8s. No music, no text, no captions. 100% consistency with all reference images.
```

### Clip 8 — `v2_08_mara_4thwall.mp4` (`Camera B` — SILENT 4TH-WALL ENDING)
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Cinematic reverse close-up matching the exact framing of the second image inside the office from the first image, featuring Mara from the third image. Completely silent reaction shot (only subtle office room tone, zero speech, mouth closed). Mara's hopeful smile vanishes instantly; she slowly turns her head slightly to stare DEADPAN STRAIGHT INTO THE CAMERA LENS with tired disbelief and gives one slow blink. No music, no text, no captions. 100% consistency with all reference images.
```

---

## Step 3 — Local Assembly (`export_short.py` v2, `$0.00`)
Once all 8 clips are saved in `02_raw_clips/v2/`, we will assemble `EP01_the_fee_meeting_v2_final.mp4` with:
- Continuous `00_SHARED_ASSETS/sfx/office_room_tone_cc0.wav` (`-28 dB`) spanning every cut seamlessly.
- Speaker-colored pop-in captions (`Primary` = Doug warm gold, `SpeakerB` = Mara ice-cyan, `Punch` = `"FORTY DOLLARS."` bold orange-red).
- Smooth slow FFmpeg punch-in zoom (`1.0x -> 1.16x`, `zoom_y: 0.35`) on Clip 8 (Mara's 4th-wall camera stare) + crisp punch-in (`1.0x -> 1.08x`) on Clip 3 (`"Think bigger!"`).
- Full `qa_gate.py` (9/9) + `check_publish_ready.py` check.
