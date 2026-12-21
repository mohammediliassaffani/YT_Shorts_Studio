# TEST01_three_friends_street — Production Prompt Pack (Universal Colab Pro Pipeline)

## 1. Phase 0 — Smart Engine Selector Gate (LOCKED PER USER OVERRIDE)

| Layer | Selected Engine | Alternate Option | Cost / Specs | Lock Reason |
| :--- | :--- | :--- | :--- | :--- |
| **Image** | **FLUX 3 Image Klein** (Colab Pro L4) | Nano Banana 3 (AI Studio / `$0.0336/img` API) | **`$0.00` GCP API**, `~2.73 CU/hr`, `16` steps, up to `10` `<ref_image_N>` refs, FLUX Kommunity v1.0 | **User override:** full `$0` API multi-character keyframe consistency (`<ref_image_0/1/2>`) |
| **Video** | **LTX-2.5 Distilled FP8** (Colab Pro A100) | Gemini Omni 1.2 Flash (Google Flow UI / API) | **`$0.00` GCP API**, `~9.59 CU/hr`, native audio/speech, `241f + 121f` continuous | **User override:** automated `$0` pipeline with native Moroccan Darija audio & long continuous tracking shots *(Note: Omni 1.2 Flash via Flow UI remains fallback if 3-person live-action walking physics needs reroll.)* |

---

## 2. Episode Brief, Visual Style Lock & 15s 2-Clip Continuous Script
- **Episode ID:** `TEST01_three_friends_street`
- **Track / Style:** `Realistic/Cinematic` — **live-action 35mm golden-hour street footage**, authentic real humans, natural skin texture, shallow depth of field, smooth backward front-tracking gimbal camera (**strictly NOT cartoon, anime, or 3D CGI**).
- **Architecture:** **Single-Location 2-Clip Continuous Shot** (`241 frames` / 10s + `121 frames` / 5s = ~15s total, `9:16` vertical).
- **Setting:** Wide, lively sunlit Moroccan city boulevard lined with tall palm trees, sidewalk cafés, warm golden-hour sunlight raking from frame-left, soft-focus pedestrians in the distance.
- **Audio Strategy:** Immediate `0.0s` sunlit boulevard ambience + natural Moroccan Darija turn-taking banter + laughter; **zero commercial BGM** (100% Creator Pool safe). Phase 4 burns clean dual Darija/English safe-zone subtitles.

### Cast & Locked Left-to-Right Spatial Positions
| Position | Ref Tag | Layout Region `[ymin, xmin, ymax, xmax]` | Character ID & Locked Visual Anchors |
| :--- | :--- | :--- | :--- |
| **Left** | `<ref_image_0>` | `[220, 40, 920, 380]` | **Karim** (`char_karim_01`) — mid-20s Moroccan man, short dark curly hair, neatly trimmed beard, **olive green bomber jacket** unzipped over **white crew-neck t-shirt**, dark jeans |
| **Center** | `<ref_image_1>` | `[230, 320, 920, 680]` | **Salma** (`char_salma_01`) — mid-20s Moroccan woman, warm smile, dark wavy shoulder-length hair, **mustard yellow knit sweater**, **tan-brown crossbody leather bag**, dark jeans |
| **Right** | `<ref_image_2>` | `[220, 620, 920, 960]` | **Youssef** (`char_youssef_01`) — mid-20s Moroccan man, **thin dark-framed eyeglasses**, short neat dark hair, light stubble, **navy blue denim jacket** over light grey t-shirt, dark chinos, casual sneakers |

### Dialogue & Timing Script (`2.2–2.6 wps`, Zero Overlap)
| Clip | Time | Frames | Speaker / Action | Dialogue (Moroccan Darija) | Phase 4 English Subtitle |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `01_banter_walk` | 0.0–1.4s | `241` | **0.0s Audio Hook:** All 3 walk forward together | *(boulevard ambience, footsteps, café murmur, palm breeze)* | — |
| `01_banter_walk` | 1.4–4.2s | `241` | **Karim (left)** glances at friends, small open-hand gesture | `"Fin ghadin nsherbo qahwa lyoum?"` | `(Where are we grabbing coffee today?)` |
| `01_banter_walk` | 4.5–7.5s | `241` | **Salma (center)** smiles warmly, nods | `"F l-qahwa li hda l-bahr, bhal dima!"` | `(At the café by the sea, like always!)` |
| `01_banter_walk` | 7.5–9.2s | `241` | All 3 share a warm chuckle mid-stride | *(soft warm chuckle)* | — |
| `01_banter_walk` | 9.2–10.0s | `241` | **Silent walking tail** (prepares `clip1_last_frame.png`) | *(boulevard ambience only)* | — |
| `02_laugh_punchline` | 10.0–12.5s | `121` | **Youssef (right)** grins, playful hand gesture toward Karim | `"Ghir b-shart, nta li tkhless had l-merra!"` | `(Only on one condition — you're paying this time!)` |
| `02_laugh_punchline` | 12.5–14.2s | `121` | Karim laughs with open-hand shrug; Salma laughs warmly | *(natural joyful laughter)* | — |
| `02_laugh_punchline` | 14.2–15.0s | `121` | **Silent laughing stride tail** | *(boulevard ambience only)* | — |

---

## 3. Physics & Spatial Blocking Gate (`film-crew` Pre-Flight Audit)
- **Prop Separation (`PASS`):** Zero handheld cups/phones near faces. Salma's tan-brown crossbody leather bag stays strapped neatly across her chest. All conversational hand gestures stay relaxed at chest height without crossing another character's face.
- **Action Budget (`PASS`):** Clip 1 (10s) = steady forward walk + 2 brief turn-taking gestures. Clip 2 (5s) = steady forward walk + 1 playful hand gesture -> group laughter.
- **Anti-Drift Guardrails (`PASS`):**
  - Never swap jackets/sweater between the 3 friends; never drop Salma's crossbody bag; never remove Youssef's eyeglasses; natural five-fingered hands (no extra/merged limbs); strictly live-action photorealism (no cartoon, anime, CGI, or plastic skin).
- **Highest-Risk Shot:** `01_banter_walk` (241f multi-speaker lip-sync across 3 walking real humans in LTX-2.5).
- **Single-Variable Reroll Plan:**
  - If two speakers blur lip-sync in Clip 1 -> adjust `--seed` or shorten pauses explicitly (`"Karim speaks first while Salma and Youssef listen smiling, then Salma responds"`).
  - If Youssef's eyeglasses disappear in Clip 2 -> rerun Clip 2 with stronger `"thin dark-framed rectangular eyeglasses clearly visible on Youssef's face"`.
  - If walking gait warps legs -> switch video fallback to **Gemini Omni 1.2 Flash** (Google Flow UI).

---

## 4. Section A — Full Detailed FLUX 3 Image Klein Captions (`768x1344`, `16 steps`, `pup` Disabled)

### `00_char_karim_master` (`--seed 42`, `--steps 16`)
```text
Candid live-action 35mm golden-hour medium portrait photograph of Karim, a mid-20s Moroccan man with warm light-olive skin, authentic natural skin texture, short dark curly hair, neatly trimmed dark beard, and a relaxed warm smile. He wears an unzipped olive green nylon bomber jacket over a crisp white crew-neck cotton t-shirt and dark slim jeans. He stands facing the camera naturally on a softly blurred sunlit Moroccan city boulevard lined with tall palm trees and sidewalk cafe awnings. Warm late-afternoon golden-hour sunlight rakes softly from frame-left with natural cool skylight bounce fill, shallow depth of field, subtle organic 35mm film grain, natural clothing creases, photorealistic real human street photography. Strictly live-action real human, never cartoon, never anime, never 3D CGI, no text, no watermark.
```

### `00_char_salma_master` (`--seed 42`, `--steps 16`)
```text
Candid live-action 35mm golden-hour medium portrait photograph of Salma, a mid-20s Moroccan woman with warm light-olive skin, authentic natural skin texture, subtle everyday makeup, natural dark wavy shoulder-length hair, and a bright warm smile. She wears a textured chunky-knit mustard yellow sweater, a tan-brown leather crossbody bag strapped diagonally across her shoulder and waist, and dark jeans. She stands facing the camera naturally on a softly blurred sunlit Moroccan city boulevard lined with tall palm trees and outdoor cafe tables. Warm late-afternoon golden-hour sunlight rakes softly from frame-left with natural cool skylight bounce fill, shallow depth of field, subtle organic 35mm film grain, natural knit fabric texture, photorealistic real human street photography. Strictly live-action real human, never cartoon, never anime, never 3D CGI, no text, no watermark.
```

### `00_char_youssef_master` (`--seed 42`, `--steps 16`)
```text
Candid live-action 35mm golden-hour medium portrait photograph of Youssef, a mid-20s Moroccan man with warm light-olive skin, authentic natural skin texture, thin dark-framed rectangular eyeglasses clearly visible over friendly dark eyes, short neat dark hair, light stubble, and an easy warm grin. He wears an unbuttoned navy blue denim jacket over a heather light grey crew-neck t-shirt, dark chinos, and casual low-top sneakers. He stands facing the camera naturally on a softly blurred sunlit Moroccan city boulevard lined with tall palm trees and sidewalk cafe awnings. Warm late-afternoon golden-hour sunlight rakes softly from frame-left with natural cool skylight bounce fill, shallow depth of field, subtle organic 35mm film grain, authentic denim texture, photorealistic real human street photography. Strictly live-action real human, never cartoon, never anime, never 3D CGI, no text, no watermark.
```

### `clip1_start` (`clip1_start_s42` `--seed 42` & `clip1_start_s108` `--seed 108`, `--steps 16`)
**Ordered Refs:** `--ref-image <KARIM_MASTER>` (`<ref_image_0>`), `--ref-image <SALMA_MASTER>` (`<ref_image_1>`), `--ref-image <YOUSSEF_MASTER>` (`<ref_image_2>`).
```text
Candid live-action 35mm golden-hour street cinema still, 9:16 vertical composition, eye-level medium-wide shot. Three real Moroccan friends walk side-by-side toward the camera down a wide, lively sunlit city boulevard lined with tall palm trees, warm sidewalk cafes, umbrellas, and softly blurred distant pedestrians. On the left in region [220, 40, 920, 380] is Karim from <ref_image_0>, the exact same mid-20s Moroccan man with short dark curly hair, neatly trimmed beard, wearing his unzipped olive green bomber jacket over a white crew-neck t-shirt and dark jeans, mid-stride with a relaxed smile. In the center in region [230, 320, 920, 680] is Salma from <ref_image_1>, the exact same mid-20s Moroccan woman with dark wavy shoulder-length hair, wearing her textured mustard yellow knit sweater, tan-brown crossbody leather bag strapped diagonally across her chest, and dark jeans, smiling warmly mid-stride. On the right in region [220, 620, 920, 960] is Youssef from <ref_image_2>, the exact same mid-20s Moroccan man wearing his thin dark-framed rectangular eyeglasses, navy blue denim jacket over a heather light grey t-shirt, dark chinos, and casual low-top sneakers, grinning casually mid-stride. Natural golden-hour sunlight rakes from frame-left casting soft warm sidewalk shadows, authentic natural skin texture, natural five-fingered hands, shallow depth of field, subtle 35mm film grain, clean upper sky headroom and clear lower pavement safe zones. Never swap jackets or outfits between characters, never remove Youssef's eyeglasses, never drop Salma's crossbody bag, never cartoon, never anime, never 3D CGI, no text, no watermark.
```

---

## 5. Section B — 2-Clip Single-Location LTX-2.5 Prompts (`576x1024`, `241f + 121f`)

### Clip 1 — `01_banter_walk` (`241 frames` / 10s, from approved `clip1_start`)
```text
Photorealistic live-action 35mm golden-hour street footage captured on a smooth backward front-tracking gimbal camera moving at walking pace ahead of three Moroccan friends striding side-by-side toward the camera down a wide sunlit boulevard lined with tall palm trees, lively outdoor cafes, and soft-focus distant pedestrians, with warm golden sunlight raking from frame-left. Immediately from 0.0s, crisp sunlit boulevard ambience plays clearly: soft distant city traffic hum, gentle breeze rustling palm leaves, warm distant cafe murmur, and rhythmic sneakers stepping softly on stone pavement. Keeping exact locked identities and outfits throughout — on the left, Karim in his unzipped olive green bomber jacket over a white t-shirt with short curly hair and trimmed beard; in the center, Salma in her mustard yellow knit sweater with dark wavy hair and tan-brown leather crossbody bag strapped across her chest; on the right, Youssef in his thin dark-framed rectangular eyeglasses, navy blue denim jacket over a light grey t-shirt, dark chinos, and casual sneakers — they walk smoothly toward the lens chatting naturally. Karim turns slightly toward his friends and gestures lightly with one natural open hand at chest height while asking warmly in clear natural Moroccan Darija: "Fin ghadin nsherbo qahwa lyoum?" Salma smiles brightly, nods while keeping walking, and replies cheerfully in natural Moroccan Darija: "F l-qahwa li hda l-bahr, bhal dima!" All three share a brief warm chuckle as Youssef grins behind his glasses, finishing with a calm relaxed walking smile hold while keeping exact camera framing and lighting. Never swap outfits, never remove Youssef's eyeglasses, never drop Salma's crossbody bag, natural five-fingered hands, authentic human skin texture, strictly live-action real humans, never cartoon or 3D CGI, zero background music.
```

### Clip 2 — `02_laugh_punchline` (`121 frames` / 5s, Last-Frame Chained from `clip1_last_frame.png`)
```text
Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only. Photorealistic live-action 35mm golden-hour street footage maintaining the exact backward gimbal tracking speed, sunlit palm-lined Moroccan boulevard, warm frame-left golden sunlight, and soft-focus cafe background. All three friends keep walking forward smoothly in their exact positions and locked outfits: Karim on the left in his olive green bomber jacket over a white t-shirt with short curly hair and trimmed beard, Salma in the center in her mustard yellow knit sweater with dark wavy hair and tan-brown leather crossbody bag across her chest, and Youssef on the right wearing his thin dark-framed rectangular eyeglasses, navy blue denim jacket over a light grey t-shirt, and dark chinos. Youssef leans in playfully with a big grin, points casually toward Karim with one relaxed natural hand, and jokes warmly in clear Moroccan Darija: "Ghir b-shart, nta li tkhless had l-merra!" Karim bursts into genuine laughter with a playful open-hand shrug while Salma laughs warmly beside him as all three continue striding forward into a cheerful final smiling hold. Native synced audio carries clear boulevard ambience, rhythmic footsteps, lively Moroccan Darija speech, and genuine warm laughter with zero background music. Never swap outfits, never remove Youssef's eyeglasses, never drop Salma's crossbody bag, natural five-fingered hands, authentic human skin texture, strictly live-action real humans, never cartoon or 3D CGI.
```

---

## 6. Section C — English High-RPM YouTube SEO Packaging
- **Browse Title (<60 chars):** `3 Friends Walking Through Morocco Be Like... 😂☕`
- **Search Title:** `Moroccan Friends Street Banter in Darija (With English Subtitles)`
- **Description:**
  ```text
  Three friends take a golden-hour stroll through Morocco debating where to grab coffee — until Youssef drops the classic punchline!
  With English subtitles so everyone can join the laugh. ☕😂

  #Shorts #Morocco #Darija #StreetVibes #ComedyShort
  ```
- **Tags:** `morocco, moroccan darija, street banter, three friends, comedy short, coffee with friends, moroccan humor, golden hour, youtube shorts, english subtitles`
- **Pinned Comment:** `Who ALWAYS makes their friend pay for coffee? 😂☕ Tag them below!`
- **YouTube Upload Disclosure:** **REQUIRED (`Altered or synthetic content: YES`)** — photorealistic synthetic real humans.
