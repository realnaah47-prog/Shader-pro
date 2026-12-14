# Revolution Vibrant Visuals Renewed – Realistic: extraction and audit

**Audit status:** static validation completed; in-game/device runtime validation not performed.

## Deliverables

- `Revolution-Vibrant-Visuals-Renewed-Realistic_SOURCE_EXTRACTED.zip`: byte-preserving extraction of the uploaded `.mcpack`, retaining its original wrapper folder and all 4,145 files.
- `Revolution-Vibrant-Visuals-Renewed-Realistic_v1.0.1_FIXED.mcpack`: corrected import package; `manifest.json` and `pack_icon.png` are at archive root.
- `Shader-Pro-source-inventory.csv`: complete 4,145-file path/size/SHA-256 index.
- `Shader-Pro-source-sha256.txt`: per-file SHA-256 list for the extracted source tree.

## Source inventory

- Original archive: **44,058,930 bytes**; valid ZIP, `testzip()` returned no corrupt entry.
- Extracted regular files: **4,145**; total uncompressed bytes: **47,103,170**.
- Extensions: **1,281 JSON**, **2,437 PNG**, **409 TGA**, **15 INI**, and **3 extensionless files**.
- Three manifest subpacks: `PBR`, `No Reflection`, and `Default Reflection`.
- Resource-pack content includes `atmospherics/`, `biomes/`, `color_grading/`, `cubemaps/`, `fogs/`, `lighting/`, `local_lighting/`, `particles/`, `pbr/`, `shadows/`, `subpacks/`, `textures/`, `ui/`, and `water/`, plus `blocks.json`, `manifest.json`, and `pack_icon.png`.

## Findings in the uploaded source

1. **Archive wrapper folder:** the source `.mcpack` has one top-level folder, with `manifest.json` one level below archive root. The repaired `.mcpack` is flattened so `manifest.json` is at archive root.
2. **Manifest engine minimum is stale:** source manifest says `[1, 20, 0]` although it declares `pbr`; Microsoft Learn currently documents `[1, 21, 120]` or higher for Vibrant Visuals PBR. Source also contains `cubemaps/default_cubemap.json` with schema `1.21.130`, so the repaired pack minimum is `[1, 21, 130]`.
3. **Invalid biome JSON:** `biomes/extreme_hills_plus_trees_mutated.client_biome.json` had one surplus closing brace.
4. **Non-standard JSON comments:** `lighting/deepdark_global.json` had `//` comments, invalid in strict JSON.
5. **Texture-set reference typos in all three subpacks:** `crimson_roots_pot.texture_set.json` pointed to `crimson_roots_mer_pot` instead of the present `crimson_roots_pot_mer`; `lapiz_block.texture_set.json` pointed to `lapiz_block` and `lapiz_block_heightmap` rather than present `lapis_block` and `lapis_block_heightmap` assets.
6. **Unresolved local PBR references:** `subpacks/PBR/textures/blocks/warped_trapdoor.texture_set.json` references `warped_trapdoor` and `warped_trapdoor_mer`, neither of which exists as a local image in the pack. This may depend on lower-priority/vanilla texture fallback; that behavior cannot be confirmed without Minecraft runtime testing, so it was left unchanged.
7. The source also contains 15 `desktop.ini` files and an `Update/` folder with an extensionless text file plus a nested RAR archive. These were preserved in the exact source extraction and repaired package rather than silently discarded.

## Repairs in v1.0.1

- Flattened the package root so `manifest.json` and `pack_icon.png` are root entries.
- Set `header.version` and module version to `[1, 0, 1]`.
- Generated fresh, distinct header and module UUIDs.
- Raised `min_engine_version` to `[1, 21, 130]` to cover the PBR requirement and the pack's cubemap schema.
- Removed the surplus closing brace from the affected client biome without changing its components or values.
- Removed `//` comments from `deepdark_global.json` and serialized it as strict JSON without changing its values.
- Corrected the two texture reference naming issues in each of the three subpacks.
- Preserved the remaining source assets and auxiliary files.

### New manifest identity

- Name: `Revolution Vibrant Visuals Renewed - Realistic - Fixed v1.0.1`
- Pack version: `[1, 0, 1]`
- Minimum engine: `[1, 21, 130]`
- Header UUID: `0c4e7aa0-f1cf-4cc6-bff6-bff624f51456`
- Module UUID: `ae443deb-8011-41b6-ab55-90974c8b55f9`

## Validation performed

- Source ZIP integrity: **PASS**.
- Exact extracted snapshot ZIP integrity: **PASS**, 4,145 files.
- Repaired `.mcpack` ZIP integrity: **PASS**, 4,145 files.
- Repaired package root: `manifest.json` and `pack_icon.png` found directly at root: **PASS**.
- Strict JSON parse after repairs: **1,281 / 1,281 PASS**.
- PNG/TGA decoding integrity: **2,846 / 2,846 PASS**.
- Texture-set files inspected: **1,071**; string layer references inspected: **2,604**; two unresolved local layer references remain in the one PBR warped-trapdoor texture set as noted above.
- Fog identifiers referenced by client biomes: **0 missing** among the 30 indexed fog definitions.
- Texture-set schema check: no file defines both `normal` and `heightmap`; no duplicate lighting/atmosphere/water/cubemap identifiers found in the indexed definitions.

## Not verified

- No Minecraft Bedrock process or Android device was available to import and render this pack. Therefore this is **not** a claim of 100% in-game compatibility, visual parity, Mali-GPU performance, or zero runtime warnings.
- The unresolved warped-trapdoor PBR image references need confirmation against the target game's vanilla fallback behavior.

## SHA-256

- Uploaded original `.mcpack`: `4ccbf72dff69911c9ef9adb9b0865935ffbe2b360036e03ea6609ff11d76a015`
- Exact extracted snapshot ZIP: `93944e3368b35c994e560301085bd32a2312533efffcd6952b8955baf06ceed5`
- Repaired `.mcpack` v1.0.1: `085cc82bf1d234b112ec08a63eb2bbfb164bcd399f85fa464b3a503f368defa0`

## Official references

- Vibrant Visuals resource-pack requirements: https://learn.microsoft.com/en-us/minecraft/creator/documents/vibrantvisuals/vvresourcepacks?view=minecraft-bedrock-stable
- Cubemap customization/schema: https://learn.microsoft.com/en-us/minecraft/creator/documents/vibrantvisuals/cubemapcustomization?view=minecraft-bedrock-stable
- Texture-set schema and layer rules: https://learn.microsoft.com/en-us/minecraft/creator/reference/content/texturesetsreference/texturesetsconcepts/texturesetsintroduction?view=minecraft-bedrock-stable
- Resource-pack creation/manifest setup: https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack?view=minecraft-bedrock-stable
