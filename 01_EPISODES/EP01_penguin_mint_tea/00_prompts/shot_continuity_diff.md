# Shot Continuity Diff — `EP01_penguin_mint_tea`

- **Audit Scope:** `01_EPISODES/EP01_penguin_mint_tea/00_prompts/prompt_pack.md` vs. `memory-bank/characters_registry.md`
- **Style References Folder Check:** `00_SHARED_ASSETS/style_references/` is currently empty (no style clone file yet; track purity audited directly against canonical `3d_animation` rules).
- **Registry Update Status:** `memory-bank/characters_registry.md` upgraded for `char_penguin_01` (**Pippin**) to `LOCKED_PRE_GENERATION` Canonical Character Sheet preserving all prior schema fields and locking proportions, shaders, wardrobe, hero props, and `EP01` environment/lighting invariants.

---

## 1. Verified Invariants

- **Track Purity (`3d_animation`):** Every Nano Banana 3 prompt, Google Flow / Omni 1.2 Flash clip (Clips 1–3), LTX-2.5 clip (Clips 1–3), and Thumbnail prompt stays strictly within stylized Pixar/DreamWorks feature 3D animation (`non-photorealistic` explicitly locked in Flow `[1]` and `[6]` and Nano Banana 3 environment/full-body sheets). Zero photorealistic lens/camera leakage detected.
- **Reference Image Cap (`<= 6`):** All three Google Flow / Omni 1.2 Flash prompts bind **exactly 5 reference images** (`[location_style_image_0]`, `[location_style_image_1]`, `[character_0_image_0]`, `[character_0_image_1]`, `[character_0_image_2]`).
- **Core Character & Wardrobe Anchors:** Pippin's `~3.2` head proportions, matte slate-black back plumage, plush snow-white belly, tangerine-orange webbed feet/beak, glossy dark-amber eyes with twin specular catchlights, three-feather crown tuft, crooked crimson Moroccan velvet fez (`tarboush`) with jet-black silk tassel, and cream-and-saffron striped wool scarf are aligned across the character sheets and Flow Clips 1–3.
- **Audio & Loop Continuity:** Zero background music across all Flow and LTX-2.5 prompts (YPP Creator Pool clean). Seamless visual + dialogue loop bridge (`"...round two—let's try..."` -> `"Making Moroccan mint tea at minus forty..."`) and Frame 1 / end-pose alignment (`[location_style_image_1]`) are consistent across Sections 1, 3, 4, 5, and 6.
- **Hero Props Continuity:** Hammered silver `berrad`, engraved round `siniya` tray, gold-rimmed fluted tea glass, hammered brass sugar bowl with white sugar cubes, and vivid emerald spearmint sprig are preserved across the episode arc.

---

## 2. Drift Warnings & Suggested Prompt Token Fixes

1. **[HIGH — Anatomy Drift] Flow Clip 3 (`03_loop_punchline.mp4`, Section 5, `[5. ACTION & MICRO-EXPRESSIONS]`, `2.6s–5.4s`)**
   - **Issue:** Uses `"a brief comical toothy shiver"`, which risks generating human/cartoon teeth inside Pippin's smooth penguin beak (contradicting `[character_0_image_1]`'s `"smooth rounded orange inner-beak geometry and neat rosy stylized tongue"`).
   - **Suggested Fix:** Replace `"brief comical toothy shiver"` with `"brief comical beak-chattering shiver"`.

2. **[MEDIUM — Prop Omission on Scale Anchor / I2V First Frame] Nano Banana 3 `[location_style_image_1]` (Section 4, Asset #2)**
   - **Issue:** Omits the `tiny portable hammered brass camp burner` (present in `[location_style_image_0]` and Flow Clips 1–3 `[1]`) and omits the `cool pale glacier-blue bounce fill` from below. Because `[location_style_image_1]` is also the I2V first frame for LTX-2.5 Clip 1, omitting the burner risks it popping in/out between cuts.
   - **Suggested Fix:** Add `"beside a tiny portable hammered brass camp burner emitting a gentle warm amber-blue flame"` to the counter prop list, and add `"plus cool pale glacier-blue bounce fill from the snow floor below"` to the lighting clause.

3. **[MEDIUM — Multi-Shot Cut 2 Re-Identification Drift] LTX-2.5 Clip 2 & Clip 3 (Section 6)**
   - **Issue:** After `"A hard cut transitions to..."`, Cut 2 in both LTX-2.5 Clip 2 and LTX-2.5 Clip 3 compresses Pippin's re-identification to `"Pippin in his crooked crimson fez and cream-and-saffron striped scarf"` (dropping `matte slate-black plumage`, `snow-white belly`, `tangerine-orange webbed feet and rounded beak`, `three-feather crown tuft`, `jet-black silk tassel` on Cut 2 entry, and `cool glacier-blue snow bounce fill` + `pastel-cyan polar sky`). Also omits `"non-photorealistic"` in LTX-2.5 Clips 1–3.
   - **Suggested Fix:** Add `"non-photorealistic"` after `Pixar and DreamWorks CGI quality/look` in Clips 1–3, and immediately after `"A hard cut transitions to..."` in Clip 2 Cut 2 and Clip 3 Cut 2 repeat the invariant anchor block: `"under identical warm frame-left golden sunlight, cool glacier-blue snow bounce fill, and pastel-cyan polar sky, re-framing Pippin (matte slate-black plumage, snow-white belly, tangerine-orange webbed feet and rounded beak, three-feather crown tuft, crooked crimson velvet fez with swinging black silk tassel, and cream-and-saffron striped wool scarf)"`.

4. **[LOW — Beak Color & Tuft Omission] Nano Banana 3 Thumbnail / Cover Frame Prompt (Section 7)**
   - **Issue:** States `"beak open"` without `"tangerine-orange"`, omits `"three-feather crown tuft"`, omits `"non-photorealistic"`, and shifts `"crisp pastel-cyan polar sky"` to `"deep pastel-cyan polar sky"`.
   - **Suggested Fix:** Change to `"non-photorealistic Pixar and DreamWorks CGI quality"`, `"smooth rounded tangerine-orange beak open, three-feather crown tuft"`, and `"crisp pastel-cyan polar sky with cool glacier-blue snow bounce fill"`.

5. **[LOW — Minor Reference Sheet & Prop Continuity Polish]**
   - **`[character_0_image_1]` (Section 4, Asset #4):** Mentions `"snow-white facial cheek patches"` (not mentioned in `[character_0_image_0]`/`[character_0_image_2]`) and omits `"non-photorealistic"`. Align wording if facial markings drift during Nano Banana 3 generation.
   - **`[character_0_image_0]` vs `[character_0_image_2]`:** Scarf tails rest `"on his chest"` (front) vs `"over the side shoulder"` (3/4); standardize both to `"resting neatly at his front chest"` for cleaner turnaround lock.
   - **Flow Clip 3 (`03_loop_punchline.mp4`, `2.6s–5.4s`):** Clarify where the `berrad` teapot is while Pippin sips the glass (`"with the hammered silver teapot held down at his side"` or `"set briefly beside the tray"`) so the teapot does not pop out and back in at `5.4s`.

---

## 3. Proposed New Registry Entries

- None required beyond the `char_penguin_01` (**Pippin**) canonical sheet lock already applied to `memory-bank/characters_registry.md`. Once the 3 `character_0_image_*.png` sheets are generated and saved into `00_SHARED_ASSETS/characters_library/char_penguin_01/`, update `Status` from `LOCKED_PRE_GENERATION` to `LOCKED_WITH_REFS`.
