# Pre-Publish Retention, Safe-Zone & High-RPM Audit — `EP01_penguin_mint_tea`

> **Audited Files:**
> - `01_EPISODES/EP01_penguin_mint_tea/00_prompts/prompt_pack.md`
> - `.agents/rules/04-editing-style.md`
> - `memory-bank/active_context.md`
>
> **Target Benchmarks:** VVSA `>70%` (`>80%` viral) | APV `>100%` (looping ~25–30s format) | Engaged Views clean (`$0` licensed music carve-out)

---

## 1. 0–3s Stop-Scroll Gatekeeper (VVSA) — `WARN`

### Findings
- **Frame 1 Visual Intrigue (`PASS`):** Opens *in media res* locked to `location_style_image_1.png`—chubby stylized penguin in a crooked crimson fez wobbling on an ice footstool, holding a steaming hammered silver `berrad` sky-high in Antarctica. Zero logo, zero greeting, zero fade-in. High warm-vs-cool color contrast immediately stops the thumb.
- **First Spoken Line Timing (`PASS`):** Opens at `0.3s` (`"Making Moroccan mint tea at minus forty..."`), well inside the `<1.5s` stop-scroll gate (`0.0s–0.3s` is a brief breath intake + steam whoosh).
- **Mute-Readable Hook Text (`WARN` -> PATCHED):** Original Section 3 used `MINT TEA IN ANTARCTICA?!` (**4 words**), exceeding the `04-editing-style.md` **3 words max per cue** rule. **Patched in `prompt_pack.md` to `TEA AT -40°?!` (3 words).**
- **Spoken Hook Sharpness (`WARN`):** `"Making Moroccan mint tea at minus forty..."` is clear and establishes the premise quickly, though slightly descriptive rather than urgent. Three punchier A/B variants below for optional testing.

### 3 Punchier Hook Variants (0–3s A/B Options)
1. **Stakes / Impossibility Question:**
   - **Spoken (`0.2s–2.8s`):** `"Can you pour hot mint tea at minus forty?!"`
   - **On-Screen (3 words):** `TEA AT -40°?!`
2. **Urgent Warning / Disaster Tease:**
   - **Spoken (`0.2s–2.9s`):** `"Never pour Moroccan tea in Antarctica—watch this!"`
   - **On-Screen (3 words):** `NEVER DO THIS!`
3. **Rule-Break Curiosity Gap (Pairs with Clip 1 beat):**
   - **Spoken (`0.2s–2.9s`):** `"Rule one at minus forty: don't pour slow!"`
   - **On-Screen (3 words):** `DON'T POUR SLOW!`

---

## 2. Runtime & End-to-Start Loop Seam — `WARN`

### Findings
- **Runtime Window (`PASS`):** `3 x 10s` raw clips trimmed to `~27–28s` hits the requested `~25–30s` sweet spot with zero risk of hitting the 58–60s Shorts cutoff.
  - *Doc Drift Note:* `memory-bank/active_context.md` previously referenced `4 x 10s clips` (`01_hook.mp4 ... 04_punchline.mp4`) — **updated to `3 x 10s clips`.**
- **Loop Bridge (`PASS` on concept / `WARN` on dead-air timing):**
  - Clip 3 (`03_loop_punchline.mp4`, `5.9s–9.1s`) ends on `"Delicious! Okay, round two—let's try..."`, bridging syntactically into Clip 1 (`0.3s–3.2s`) `"Making Moroccan mint tea at minus forty..."` while matching `location_style_image_1.png` pose/framing.
  - **Pacing Drag Risk at Loop Seam:** Clip 3 ends with a `0.9s` silent triumph hold (`9.1s–10.0s`) and Clip 1 begins with a `0.3s` breath/steam beat (`0.0s–0.3s`). Uncut, that creates a **1.2s speech gap** right inside `"let's try [1.2s pause] Making..."`.
  - **Inter-Clip Hold Drag:** Clip 1 tail (`0.9s`) + Clip 2 head (`0.4s`) = `1.3s` gap; Clip 2 tail (`0.8s`) + Clip 3 head (`0.4s`) = `1.2s` gap.

### Montage Engineer Trim & Sync Notes (Added to `prompt_pack.md`)
1. **Loop Seam Trim (Critical):** Trim Clip 3 tail hold from `0.9s` -> **`0.15s–0.25s`** and Clip 1 head from `0.3s` -> **`0.10s–0.15s`**. Combined loop pause = **`~0.25s–0.40s`**.
2. **Clip 1 -> Clip 2 Cut:** Trim Clip 1 tail hold to **`~0.45s`** and Clip 2 head to **`~0.15s`** (`~0.6s` total reaction beat).
3. **Clip 2 -> Clip 3 Cut:** Trim Clip 2 tail hold to **`~0.45s–0.50s`** at peak 30° tilt tension so Clip 3's `0.0s` glass-shatter hits immediately on the cut.
4. **SFX Alignment:** Re-sync Section 7 `sfxmint` cues after trimming silent holds (final runtime ~`26.5s–27.5s`).

---

## 3. Shorts UI Safe Zones (`9:16 1080x1920`) — `WARN`

### Findings
- **3-Word Caption Rule (`WARN` -> PATCHED):** `01_hook.mp4` (`0.3s–3.2s`) updated from 4-word `MINT TEA IN ANTARCTICA?!` to 3-word **`TEA AT -40°?!`**. All 9 cues are now `2–3` words (`PASS`).
- **Vertical Safe-Zone Bounds (`WARN` -> NOTE ADDED):** `MarginV: 360` (`04-editing-style.md` default) sits `120px` inside the bottom `25%` (`480px`) on `1080x1920`. Added montage check to test/bump **`MarginV: 440–480`** against a 9:16 Shorts UI mask so 2-line titles + audio pills never crowd burned-in captions.
- **Focal Action Bounds (`PASS`):** Pippin sits centered-left in the middle `60%` safe zone, clear of the right-side Shorts button column and upper/lower UI quarters.
- **May 2026 Realistic AI-Disclosure Overlay (`PASS`):** Strict stylized `3d_animation` track — does not trigger the realistic on-video AI-disclosure overlay zone.

---

## 4. Tier-1 English High-RPM Packaging — `PASS`

### Findings
- **Title Options (`PASS`):** Option 1 `Penguin Makes Moroccan Mint Tea in Antarctica!` (**46 chars**), Option 2 `What Happens Pouring Hot Tea at -40°C? (Pippin)` (**47 chars**), Option 3 `3D Penguin Tries Moroccan High-Pour Mint Tea! #Shorts` (**53 chars** — updated exact counts in `prompt_pack.md`).
- **Description & Hashtags (`WARN` -> PATCHED):** Removed `"Watch until the loop"` and the iced-tea spoiler from Line 1; 2 lines + 5 hashtags retained cleanly.
- **Pinned Comment (`PASS`):** Strong A/B vote (`msemen pancakes` vs `sizzling tagine`) seeding future long-form compilation.
- **Spoken Phrasing & RPM (`PASS` -> POLISHED):** Updated `"pour from high"` -> `"pour from up high"` (natural Tier-1 idiom, `8 w / 3.0s = 2.67 wps`, inside `2.2–2.8 wps`). Zero licensed music (`100%` Creator Pool ad share).

---

## Verdict Summary & Applied Patches

| Audit Section | Pre-Patch Verdict | Status After Patch |
| :--- | :---: | :--- |
| **1. 0–3s Stop-Scroll Gatekeeper** | `WARN` | Hook text shortened to 3 words (`TEA AT -40°?!`); 3 A/B spoken hook variants preserved above. |
| **2. Runtime & Loop Seam** | `WARN` | Montage trim targets (`0.15–0.25s` Clip 3 tail, `0.10–0.15s` Clip 1 head) added to `prompt_pack.md`; `active_context.md` updated to `3 x 10s`. |
| **3. Shorts UI Safe Zones** | `WARN` | All 9 cues `<=3` words; `MarginV: 440–480` check added to `prompt_pack.md`; `3d_animation` clear of realistic AI overlay. |
| **4. Tier-1 High-RPM Packaging** | `PASS` | Exact title char counts fixed (`46/47/53`), description spoiler removed, `"pour from up high"` idiom applied. |
