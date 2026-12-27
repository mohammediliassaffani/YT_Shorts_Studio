# EP01_the_fee_meeting — Pilot Production Pack (`3d` Office Comedy)

- **Audit Status:** `PLANNED` *(pre-generation — never `PASS` until `qa_gate.py` measures final MP4)*
- **Series:** Fictional Company Office Comedy — **`Surcharge Labs`** *(verified unused as a company/YouTube channel; bio: `"Inside Surcharge Labs — where every meeting costs extra. Animated with AI tools."`)*
- **Style Preset:** `3d` (`Stylized 3D animated film, soft global illumination, expressive faces.`)
- **Audience:** `not_made_for_kids` (general audience, ages 18–45, Tier-1 US/UK/CA/AU focus)
- **AI Disclosure:**
  - Platform realism checkboxes: `false` (stylized non-realistic 3D animation)
  - **LTX-2.x License Written Disclosure (`[O10]` — REQUIRED):** `"Animated with AI tools."` in **every video description and channel bio**
- **Target Market Anchor (1 market per episode):** US corporate office satire (`salaried hours`, `promoted`, `fees`, `$40`)
- **Audio Rule:** Native LTX-2.5 English dialogue + subtle office room tone / chair foley (**ZERO music tracks**)

---

## Phase 0 — Smart Engine Selector Table (Dual `$0.00` A/B Test Approved)

| Route | Image Engine | Video + Synced English Audio | GCP API Cost | Notes |
| :--- | :--- | :--- | :---: | :--- |
| **Route A — Google Free UI (AI Studio / Flow)** | **Nano Banana 3** (`9:16`, `0` Flow credits / Pro daily quota) | **Gemini Omni 1.2 Flash** (Flow `360p` = `10` cr + **FREE `0`-credit `1080p` upscale**) | **`$0.00`** | Zero Colab CU burn; embeds C2PA/SynthID metadata (safe) |
| **Route B — Colab Pro Automated** | **FLUX 3 Image Klein** (L4, `864x1536`, `16` steps, up to 10 refs) | **LTX-2.5 Distilled FP8** (A100, `576x1024`, `24 fps`, `241f + 241f`, `ref_strength=1.0`) | **`$0.00`** | `~0.5 CU` L4 Batch 1 + `~1.0–1.5 CU` A100 |
| **Export & QA (Both Routes)** | — | **Local FFmpeg NVENC + `qa_gate.py`** (`1080x1920`, `24 fps`, `-14 LUFS`) | **`$0.00`** | `0 CU` |

> **Cross-Engine A/B Interoperability:** Approved Nano Banana 3 PNGs saved in `01_refs/` can feed directly into **both** **Gemini Omni 1.2 Flash** (Flow UI) AND **LTX-2.5** (Colab A100) for a fair apples-to-apples comparison!

---

## Locked Verbatim Character & Location Blocks

- **Mara (`char_mara_01`, cobalt blue):**
  `Mara, a stylized 3D animated woman in her late 20s with warm expressive dark eyes, sleek dark-brown chin-length bob hair with a side part, slim matte-black rectangular glasses, wearing a tailored cobalt-blue blazer over a crisp white crew-neck blouse and dark charcoal trousers, calm dry-humored expression.`
- **Doug (`char_doug_01`, burgundy):**
  `Doug, a stylized 3D animated man in his early 40s with a boxy jaw, neat slicked-back sandy-brown hair with subtle silver temples, thick expressive eyebrows, wearing a burgundy knit sweater-vest over a light-gray collared button-down shirt, a slightly crooked mustard-gold tie, and a blank blue lanyard badge clipped to his chest with no readable text, overly enthusiastic wide grin.`
- **Conference Room (`loc_office_conf_01`):**
  `A modern glass-walled corporate conference room in stylized 3D animation, warm soft daylight streaming through horizontal window blinds, a clean pale-wood conference table in the center foreground, minimalist gray ergonomic chairs, muted gray-and-teal acoustic wall panels, a lush potted ficus plant in the corner, completely empty of people, zero readable text on whiteboards or walls, soft global illumination.`

---

## Phase 2A — L4 Batch 1 (10 Images, `864x1536`, `16` steps, `$0.00` GCP API)

### 1. `00_char_mara_master` (Seeds: `42`, `108`, `7`, `21`)
```text
Stylized 3D animated film, soft global illumination, expressive faces. Medium close-up waist-up front-facing character portrait against a clean, softly lit neutral light-gray studio background. Mara, a stylized 3D animated woman in her late 20s with warm expressive dark eyes, sleek dark-brown chin-length bob hair with a side part, slim matte-black rectangular glasses, wearing a tailored cobalt-blue blazer over a crisp white crew-neck blouse and dark charcoal trousers, calm dry-humored expression. Even flattering studio lighting, crisp silhouette, clean 3D shading, zero text, zero logos, vertical 9:16 framing.
```

### 2. `00_char_doug_master` (Seeds: `42`, `108`, `7`, `21`)
```text
Stylized 3D animated film, soft global illumination, expressive faces. Medium close-up waist-up front-facing character portrait against a clean, softly lit neutral light-gray studio background. Doug, a stylized 3D animated man in his early 40s with a boxy jaw, neat slicked-back sandy-brown hair with subtle silver temples, thick expressive eyebrows, wearing a burgundy knit sweater-vest over a light-gray collared button-down shirt, a slightly crooked mustard-gold tie, and a blank blue lanyard badge clipped to his chest with no readable text, overly enthusiastic wide grin. Even flattering studio lighting, crisp silhouette, clean 3D shading, zero text, zero logos, vertical 9:16 framing.
```

### 3. `00_loc_office_conf_01` Empty Plate (Seeds: `42`, `108`)
```text
Stylized 3D animated film, soft global illumination. A modern glass-walled corporate conference room in stylized 3D animation, warm soft daylight streaming through horizontal window blinds, a clean pale-wood conference table in the center foreground, minimalist gray ergonomic chairs, muted gray-and-teal acoustic wall panels, a lush potted ficus plant in the corner, completely empty of people, zero readable text on whiteboards or walls, clean vertical 9:16 composition.
```

---

## Phase 2B — Opening Keyframe (After User Picks Mara, Doug & Room Winners)

- **`ep01_start` (Seeds: `42`, `108`, refs: `[mara_master.png, doug_master.png, office_plate.png]`):**
  *(Follows FLUX 3 `pup` Background-Plate Anti-Clipping Rule — NO "inside the exact... Preserve..." phrasing.)*
```text
Stylized 3D animated film, soft global illumination, expressive faces. Medium close-up two-shot from the waist up, eye-level camera, shallow depth of field. On the left stands the woman from the first image, Mara, a stylized 3D animated woman in her late 20s with warm expressive dark eyes, sleek dark-brown chin-length bob hair with a side part, slim matte-black rectangular glasses, wearing a tailored cobalt-blue blazer over a crisp white crew-neck blouse and dark charcoal trousers, calm dry-humored expression. On the right stands the man from the second image, Doug, a stylized 3D animated man in his early 40s with a boxy jaw, neat slicked-back sandy-brown hair with subtle silver temples, thick expressive eyebrows, wearing a burgundy knit sweater-vest over a light-gray collared button-down shirt, a slightly crooked mustard-gold tie, and a blank blue lanyard badge clipped to his chest with no readable text, overly enthusiastic wide grin. They stand comfortably side-by-side in a modern glass-walled corporate conference room matching the decor, warm daylight blinds, teal-gray acoustic panels, and lighting of the third image, with background elements softly blurred behind them. Zero readable text, vertical 9:16 framing.
```

---

## Phase 3 — LTX-2.5 Pilot Video Clips (`576x1024`, `24 fps`, `241f + 241f`, Last-Frame Chaining)

### Clip 1 — `01_fee_setup` (`241 frames` / `10.04s`, ref: approved `ep01_start`, `--ref-strength 1.0`)
```text
Stylized 3D animated film, soft global illumination, expressive faces. A static, eye-level medium two-shot in a modern glass-walled corporate conference room with warm daylight blinds softly blurred in the background. On the left stands Mara, a stylized 3D animated woman in her late 20s with sleek dark-brown chin-length bob hair, slim matte-black rectangular glasses, and a tailored cobalt-blue blazer over a crisp white blouse. On the right stands Doug, a stylized 3D animated man in his early 40s with slicked-back sandy-brown hair with silver temples, a burgundy knit sweater-vest over a light-gray collared shirt, a slightly crooked mustard-gold tie, and a blank blue lanyard badge with no text. Immediately from 0.0 seconds, audible quiet corporate office air-conditioning hum, faint fluorescent room tone, and a subtle chair creak are heard. After a brief 0.5-second beat, ONLY Doug on the right leans eagerly slightly toward Mara and speaks in an overly enthusiastic, slick adult American English male voice: "Nobody leaves this room until we invent a new fee." Doug closes his mouth grinning; ONLY Mara on the left answers in a calm, dry deadpan adult American English female voice while Doug keeps his mouth closed: "Doug, we already charge customers for the chair." Doug's grin widens excitedly and he replies alone: "Think bigger." Both hold still for a 0.8-second silent reaction beat. No music, no on-screen text, no captions. Keep both Mara and Doug's exact stylized 3D faces, matte-black glasses, cobalt-blue blazer, burgundy sweater-vest, mustard-gold tie, and blank blue badge 100% locked from the starting frame.
```

### Clip 2 — `02_fee_punchline` (`241 frames` / `10.04s`, ref: `clip1_last_frame.png`, `--ref-strength 1.0`)
*(Inspect `clip1_last_frame.png` first to verify both Mara and Doug remain fully inside frame!)*
```text
Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only. Stylized 3D animated film, soft global illumination, expressive faces, in the exact same modern glass-walled corporate conference room. Mara stays on the left in her cobalt-blue blazer, crisp white blouse, dark-brown bob, and matte-black glasses; Doug stays on the right in his burgundy knit sweater-vest, light-gray shirt, slightly crooked mustard-gold tie, and blank blue lanyard badge with no text. Subtle corporate office room tone continues uninterrupted. ONLY Mara on the left raises one eyebrow and asks in a dry, deadpan adult American English female voice while Doug stays silent: "A fee for asking about fees?" ONLY Doug on the right beams with delighted pride while Mara keeps her mouth closed: "That is beautiful. You are promoted." Mara perks up slightly and asks alone: "Great! How much is the raise?" Doug freezes into a warm, unblinking corporate smile and answers alone: "That sounds like a question about fees. Forty dollars." Mara stares at Doug in stunned deadpan silence for a 1.0-second reaction hold while Doug keeps smiling happily. No music, no on-screen text, no captions. Keep both Mara and Doug's exact stylized 3D faces, matte-black glasses, cobalt-blue blazer, burgundy sweater-vest, mustard-gold tie, and blank blue badge 100% locked from the starting frame.
```

*(Dialogue check: Clip 1 ≈ 23 words / 10.04s ≈ 2.29 wps incl. holds; Clip 2 ≈ 27 words / 10.04s ≈ 2.69 wps incl. holds — right inside our `2.2–2.8 wps` sweet spot!)*

---

## Packaging & Publish Metadata (Draft — `PLANNED`)
- **Title (<60 chars):** `When Your Boss Invents a Fee for Asking About Fees`
- **Description:**
  `Every meeting at Surcharge Labs costs extra. Which coworker acts just like Doug?`
  `Animated with AI tools.`
  `#OfficeHumor #CorporateLife #WorkplaceComedy #AnimatedShorts #WorkLife`
- **Settings (All 4 Platforms):**
  - Audience: **`not_made_for_kids`** (general audience)
  - Video Language: **`English (United States)`**
  - Auto-Dubbing: **`OFF`** (YouTube & Instagram)
  - Platform Realism Checkbox: **`false`** (stylized 3D animation)
  - LTX Written Disclosure (`[O10]`): **`true`** (`"Animated with AI tools."` in description + channel bio)
  - Music Tracks: **None (`0`)**
  - Upload Copy: same clean `~20s` `1080x1920 @ 24 fps` master across YT Shorts, IG Reels, FB Reels & TikTok (`*_reels.mp4` for IG API if automated later).

---

## Option B (Free Google UI — `$0.00` API): Nano Banana 3 & Gemini Omni 1.2 Flash Copy-Paste Prompts

> **Save location:** Put Nano Banana 3 PNGs into `01_EPISODES/EP01_the_fee_meeting/01_refs/` and Omni 1.2 Flash MP4s into `01_EPISODES/EP01_the_fee_meeting/02_raw_clips/`.
> **Note:** Uses Google AI Studio / Google Flow **FREE UI quotas** (`$0.00` from the `$100` paid API credits). Both tools embed C2PA/SynthID provenance (safe; keep enabled).

### Step 1 — Nano Banana 3 (`9:16` Vertical, Google AI Studio or Flow UI)

1. **`01_mara_master.png`** *(no ref needed)*:
```text
Stylized 3D animated film, soft global illumination, expressive faces. Medium close-up waist-up front-facing character portrait against a clean, softly lit neutral light-gray studio background. Mara, a stylized 3D animated woman in her late 20s with warm expressive dark eyes, sleek dark-brown chin-length bob hair with a side part, slim matte-black rectangular glasses, wearing a tailored cobalt-blue blazer over a crisp white crew-neck blouse and dark charcoal trousers, calm dry-humored expression. Even studio lighting, crisp silhouette, clean 3D shading, zero text, zero logos, vertical 9:16.
```

2. **`02_doug_master.png`** *(no ref needed)*:
```text
Stylized 3D animated film, soft global illumination, expressive faces. Medium close-up waist-up front-facing character portrait against a clean, softly lit neutral light-gray studio background. Doug, a stylized 3D animated man in his early 40s with a boxy jaw, neat slicked-back sandy-brown hair with subtle silver temples, thick expressive eyebrows, wearing a burgundy knit sweater-vest over a light-gray collared button-down shirt, a slightly crooked mustard-gold tie, and a blank blue lanyard badge clipped to his chest with no readable text, overly enthusiastic wide grin. Even studio lighting, crisp silhouette, clean 3D shading, zero text, zero logos, vertical 9:16.
```

3. **`03_office_room.png`** *(no ref needed)*:
```text
Stylized 3D animated film, soft global illumination. A modern glass-walled corporate conference room in stylized 3D animation, warm soft daylight streaming through horizontal window blinds, a clean pale-wood conference table in the center foreground, minimalist gray ergonomic chairs, muted gray-and-teal acoustic wall panels, a lush potted ficus plant in the corner, completely empty of people, zero readable text on whiteboards or walls, vertical 9:16.
```

4. **`04_ep01_start.png`** *(attach: **Image 1** = `01_mara_master.png`, **Image 2** = `02_doug_master.png`, **Image 3** = `03_office_room.png`)*:
```text
Stylized 3D animated film, soft global illumination, expressive faces. Medium close-up two-shot from the waist up, eye-level camera, shallow depth of field. On the left stands Mara (Image 1), wearing her exact dark-brown chin-length bob hair, slim matte-black rectangular glasses, tailored cobalt-blue blazer, white crew-neck blouse, and dark charcoal trousers, with a calm dry-humored expression. On the right stands Doug (Image 2), with his exact boxy jaw, slicked-back sandy-brown hair with silver temples, burgundy knit sweater-vest, light-gray button-down shirt, slightly crooked mustard-gold tie, and blank blue lanyard badge with no text, beaming with an overly enthusiastic wide grin. Place both standing comfortably side-by-side in the modern glass-walled corporate conference room matching Image 3 (warm daylight blinds, muted gray-and-teal acoustic panels, pale-wood table edge softly blurred). Zero readable text, vertical 9:16.
```

### Step 2 — Gemini Omni 1.2 Flash (Google Flow UI: `9:16`, `10s`, `360p` = 10 credits + FREE `0`-credit `1080p` upscale)

*(Strict <= 6-image cap: attach only **3 refs** per clip!)*

1. **`omni_01_setup.mp4` (`10s`)** — Attach:
   - `[location_style_image_0]` = `04_ep01_start.png`
   - `[character_0_image_0]` = `01_mara_master.png`
   - `[character_1_image_0]` = `02_doug_master.png`
```text
Stylized 3D animated film, soft global illumination, expressive faces, vertical 9:16. Static eye-level medium two-shot inside the modern glass-walled corporate conference room from [location_style_image_0]. On the left is Mara from [character_0_image_0] (dark-brown bob, matte-black rectangular glasses, cobalt-blue blazer, white blouse). On the right is Doug from [character_1_image_0] (slicked-back sandy-brown hair with silver temples, burgundy knit sweater-vest, light-gray shirt, slightly crooked mustard-gold tie, blank blue lanyard badge with no text). Audible office air-conditioning hum and subtle chair creak begin immediately at 0.0s. After a 0.5s beat, ONLY Doug leans eagerly toward Mara and speaks in an overly enthusiastic, slick adult American English male voice: "Nobody leaves this room until we invent a new fee." Doug closes his mouth grinning; ONLY Mara replies in a calm, dry deadpan adult American English female voice while Doug stays silent: "Doug, we already charge customers for the chair." Doug's grin widens excitedly and he says alone: "Think bigger." Hold silently for 0.8s at the end. No music, no on-screen text, no captions. 100% 1:1 consistency lock with [location_style_image_0], [character_0_image_0], and [character_1_image_0] for faces, glasses, outfits, colors, and room decor.
```

2. **`omni_02_punchline.mp4` (`10s`)** — First extract `clip1_last_frame.png` from `omni_01_setup.mp4` (or use `04_ep01_start.png`), then attach:
   - `[location_style_image_0]` = `clip1_last_frame.png` (or `04_ep01_start.png`)
   - `[character_0_image_0]` = `01_mara_master.png`
   - `[character_1_image_0]` = `02_doug_master.png`
```text
Continuous unbroken shot from the exact framing of [location_style_image_0], static locked eye-level camera, stylized 3D animated film, soft global illumination, vertical 9:16. Mara from [character_0_image_0] remains on the left; Doug from [character_1_image_0] remains on the right. Subtle office room tone continues uninterrupted. ONLY Mara raises one eyebrow and asks in a dry, deadpan adult American English female voice while Doug stays silent: "A fee for asking about fees?" ONLY Doug beams with proud delight while Mara stays silent: "That is beautiful. You are promoted." Mara perks up slightly and asks alone: "Great! How much is the raise?" Doug freezes into a warm unblinking corporate smile and answers alone: "That sounds like a question about fees. Forty dollars." Mara stares at Doug in stunned deadpan silence for a 1.0s reaction hold while Doug keeps smiling happily. No music, no on-screen text, no captions. 100% 1:1 consistency lock with [location_style_image_0], [character_0_image_0], and [character_1_image_0] for faces, glasses, outfits, colors, and room decor.
```
