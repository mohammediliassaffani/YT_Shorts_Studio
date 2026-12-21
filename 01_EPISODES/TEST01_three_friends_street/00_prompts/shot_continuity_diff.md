# TEST01_three_friends_street — Shot Continuity Diff Audit (`continuity-bible-keeper`)

**Track:** `realistic_cinematic` (live-action real humans, 35mm golden-hour)
**Status:** `PASS` (all 3 character invariants, spatial slots, and lighting locks verified across prompts)

| Element | `00_char_*_master` | `clip1_start` (`<ref_image_0/1/2>`) | `01_banter_walk` (`241f`) | `02_laugh_punchline` (`121f`) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Karim (Left)** | Olive green bomber, white t-shirt, curly dark hair, trimmed beard, dark jeans | `<ref_image_0>` in `[220,40,920,380]` | MATCH (asks coffee line) | MATCH (laughs + shrugs) | PASS |
| **Salma (Center)** | Mustard yellow knit sweater, dark wavy hair, tan-brown crossbody leather bag, dark jeans | `<ref_image_1>` in `[230,320,920,680]` | MATCH (answers sea café line) | MATCH (warm laughter) | PASS |
| **Youssef (Right)** | Thin dark-framed glasses, navy blue denim jacket, grey t-shirt, dark chinos, sneakers | `<ref_image_2>` in `[220,620,920,960]` | MATCH (listens smiling) | MATCH (delivers pay punchline) | PASS |
| **Environment** | Sunlit Moroccan boulevard, palm trees, cafés (soft blur) | Wide boulevard, cafés, soft-focus crowd | MATCH (backward tracking gimbal) | MATCH (locked angle/framing) | PASS |
| **Lighting** | Golden-hour sun from frame-left + natural skylight fill | MATCH | MATCH | MATCH | PASS |
| **Anti-Morph Guardrails** | Real human skin, natural hair/fabrics, strictly non-CGI | No outfit swap, glasses/bag locked | Natural 5 fingers, no CGI drift | Continuous unbroken shot opener | PASS |
