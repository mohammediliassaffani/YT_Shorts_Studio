---
trigger: always_on
description: "Production prompt standards and Zero-Waste Physics & Spatial Blocking Gate for Nano Banana 3 and Gemini Omni 1.2 Flash / Flow / LTX-2.5."
---
# 03 - YouTube Shorts Prompt Standards

- All prompts, spoken dialogue, titles, descriptions, and hashtags MUST be in **English** (high YouTube RPM).
- **6-Image Hard Cap:** Never reference more than **6 reference images** in a single Omni 1.2 Flash clip prompt (`[location_style_image_0]`, `[location_style_image_1]`, plus active speakers' `[character_X_image_0/1/2]`).
- **Speech Pacing:** Keep dialogue between **2.2 and 2.8 words per second** so speech finishes cleanly before the end of the clip.
- **Silent Tail:** Always end every clip with a **0.5s to 1.0s silent reaction hold** so FFmpeg cuts cleanly between clips.
- **Zero-Drift Lock:** Every master video prompt MUST end with an explicit 100% 1:1 reference consistency lock.

## Zero-Waste Physics & Spatial Blocking Gate
1. **Prop Separation:** Never crowd two similar small containers or targets (e.g., two similar small containers or handheld props) in the same active interaction zone. Explicitly anchor the exact target object and place secondary props far to the side or completely out of frame during pours and hand/limb actions.
2. **Action Budget:** Limit each 10s video clip to at most **1–2 clear physical interactions**, written with explicit `start-point -> trajectory -> target-object` wording.
3. **Mandatory `film-crew` Pre-Flight Check:** Before marking any `prompt_pack.md` ready for Google Flow or LTX-2.5, run a `film-crew` physics & object-collision audit (liquid/pour targets, hand/limb grip, prop morphing, species anatomy) and patch any drift risk before the user spends a single credit.

## LTX-2.5 & FLUX.2 Anti-Drift Rules (Colab Pro Standard)
1. **Continuous Camera Lock (Last-Frame Chaining Rule):** Whenever chaining LTX-2.5 clips via Last-Frame Chaining, NEVER request sudden camera angle or framing jumps (e.g., Medium -> Close-Up) between chained clips, because angle cuts cause LTX-2.5 to redraw the character, wardrobe, and props. Every chained clip prompt MUST begin with: `"Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only."`
2. **2-Clip Longer-Shot Default (Half the Drift):** For 15-second single-location LTX-2.5 Shorts, default to **2 clips (`241 frames` / 10s + `121 frames` / 5s)** instead of `3 x 5s` clips, cutting inter-clip drift risk in half.
3. **Strict Anti-Drift Character & Prop Lock:** Every FLUX.2 and LTX-2.5 prompt MUST explicitly repeat locked visual anchors and negative guardrails for high-drift elements:
   - **Character lock:** `[locked character traits, facial/anatomy anchors, wardrobe/headgear invariants — with explicit negative guardrails against common morphs]`.
   - **Prop lock:** `[locked hero prop shape, material, color, and key details — with explicit negative guardrails against unwanted prop substitutions]`.
4. **0.0s Audio Hook Rule:** Every Clip 1 LTX-2.5 prompt MUST explicitly specify gentle ambient/foley audio starting immediately at `0.0s` (e.g., `[subtle environmental ambience]`, `[soft prop/surface foley]`, `[gentle movement sound]`) so there is zero dead silence in the first `1.5s`.
5. **Lean L4 Keyframe Gate (2 Seeds on `clip1_start` Only):** For single-location Shorts in Phase 2 (Colab Pro L4), generate ONLY `00_char_master` (if introducing a new character) + **2 seeds (`42` and `108`) of `clip1_start`** so the user can pick the cleanest keyframe at the Visual Review Gate — do not waste Compute Units generating separate `clip2_start`/`clip3_start` images.
