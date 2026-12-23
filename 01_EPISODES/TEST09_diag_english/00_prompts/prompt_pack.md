# TEST09_diag_english — Diagnostic Prompt Pack (Task 9)

- **Audit Status:** `PLANNED` *(not yet generated or QA-verified)*
- **Style Preset:** `realistic` (`ai_label: true`, `negative_prompt: null`)
- **Prompt Opening:** `Live-action cinematic footage, natural skin texture, soft natural light.`
- **Engine:** LTX-2.5 Distilled (`v2.1`, Colab Pro A100, pinned commit `c3a7efb18256cba2d76cc32f5b47811d7c9ad642`, weights `69ecadd4932572caf956135d41cbcdbd697aa442`)
- **Video Spec:** `576x1024`, `24 fps`, `121 frames` (`5.04s`) per clip, `--ref-strength 1.0`, **Hard Cut** join
- **Seeds:** `42`, `108`, `7` per clip (6 clips total)
- **GCP API Cost:** `$0.00` (Colab Pro A100 estimate: `~1.0–1.5 hr` / `~10–15 CU`)

## Locked Keyframes (`01_refs/`)
- **Clip 1 (`kf1_karim_kitchen.png`, `864x1536`):** Karim solo in warm sunlit kitchen (approved in Task 8)
- **Clip 2 (`kf2_karim_salma_street.png`, `864x1536`):** Karim (left) & Salma (right) on golden-hour palm-lined cafe street (approved in Task 3)

## Locked Verbatim Character Traits
- **Karim (`char_karim_01`):** `Karim, a mid-20s Moroccan man with warm light-olive skin and natural skin texture, short dense dark curly hair, neatly trimmed dark beard, wearing an unzipped olive green bomber jacket over a crisp white crew-neck cotton t-shirt and dark slim jeans.`
- **Salma (`char_salma_01`):** `Salma, a mid-20s Moroccan woman with warm light-olive skin and natural skin texture, dark wavy shoulder-length hair, wearing a textured chunky-knit mustard yellow sweater, dark jeans, and a tan-brown leather crossbody bag strapped diagonally across her chest.`

---

## Clip 1 — `clip1_kitchen` (Karim Solo, `121f`, seeds `42`, `108`, `7`)
- **Ref Image:** `01_refs/kf1_karim_kitchen.png` (`--ref-strength 1.0`)
- **Spoken Line (English, ~2.5s):** `"Wait... where did my keys go?"`

```text
Live-action cinematic footage, natural skin texture, soft natural light. A static, eye-level medium close-up, front-facing, in a warm sunlit kitchen. Karim, a mid-20s Moroccan man with warm light-olive skin and natural skin texture, short dense dark curly hair, neatly trimmed dark beard, wearing an unzipped olive green bomber jacket over a crisp white crew-neck cotton t-shirt and dark slim jeans, stands facing the camera. Immediately from 0.0 seconds, audible sunlit kitchen room tone, soft fabric rustle, and faint outdoor birds are heard. After a brief 0.8-second beat, Karim pats the front pockets of his olive green bomber jacket with both hands, eyebrows rising with a puzzled look, and speaks clearly in a natural, slightly worried adult English voice: "Wait... where did my keys go?" His mouth closes completely and he glances left and right for a calm 1-second silent reaction hold. No music, no on-screen text, no captions. Keep Karim's exact face, curly dark hair, trimmed beard, unzipped olive green bomber jacket, and white t-shirt 100% locked from the starting frame.
```

---

## Clip 2 — `clip2_street` (Karim & Salma, ONLY Salma Speaks, `121f`, seeds `42`, `108`, `7`)
- **Ref Image:** `01_refs/kf2_karim_salma_street.png` (`--ref-strength 1.0`)
- **Spoken Line (English, ~2.5s):** `"Oh come on, you left them right in the door!"`

```text
Live-action cinematic footage, natural skin texture, soft natural light. A static, eye-level medium two-shot on a warm golden-hour sunlit palm-lined street beside an outdoor cafe. On the left stands Karim, a mid-20s Moroccan man with warm light-olive skin and natural skin texture, short dense dark curly hair, neatly trimmed dark beard, wearing an unzipped olive green bomber jacket over a crisp white crew-neck cotton t-shirt and dark slim jeans. On the right stands Salma, a mid-20s Moroccan woman with warm light-olive skin and natural skin texture, dark wavy shoulder-length hair, wearing a textured chunky-knit mustard yellow sweater, dark jeans, and a tan-brown leather crossbody bag strapped diagonally across her chest. Immediately from 0.0 seconds, audible golden-hour street breeze, light footsteps, and soft outdoor cafe murmur are heard. After a brief 0.8-second beat, ONLY Salma on the right smiles playfully, leans slightly toward Karim, and speaks clearly in a natural, warm teasing adult English voice: "Oh come on, you left them right in the door!" While Salma speaks, Karim on the left keeps his mouth completely closed and silent without moving his lips, reacting only with widened eyes and a sheepish half-smile, followed by a calm 0.8-second silent reaction hold. No music, no on-screen text, no captions. Keep both Karim and Salma's exact faces, hairstyles, olive green bomber jacket, mustard yellow knit sweater, and tan-brown leather crossbody bag 100% locked from the starting frame.
```
