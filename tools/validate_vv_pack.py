#!/usr/bin/env python3
"""Static validator for a Minecraft Bedrock Vibrant Visuals .mcpack.

Usage:
    python validate_vv_pack.py pack.mcpack

Checks ZIP integrity, root manifest, JSON syntax, image decoding (Pillow),
subpack declaration folders, and texture-set references. A missing local
texture reference is a warning because some packs intentionally inherit
assets from lower-priority/vanilla packs; runtime testing is still required.
"""
from __future__ import annotations

import json
import os
import sys
import zipfile
from collections import Counter
from pathlib import PurePosixPath

try:
    from PIL import Image
except ImportError:
    Image = None


def main(path: str) -> int:
    if not os.path.isfile(path):
        print(f"ERROR: file not found: {path}")
        return 2

    with zipfile.ZipFile(path) as archive:
        broken = archive.testzip()
        if broken:
            print(f"FAIL: corrupt ZIP member: {broken}")
            return 1

        names = [n for n in archive.namelist() if not n.endswith("/")]
        name_set = set(names)
        if "manifest.json" not in name_set:
            print("FAIL: manifest.json is not at the archive root")
            return 1

        manifest = json.loads(archive.read("manifest.json").decode("utf-8-sig"))
        if "pbr" not in manifest.get("capabilities", []):
            print("WARN: manifest does not declare the pbr capability")

        subpacks = manifest.get("subpacks", [])
        for subpack in subpacks:
            folder = subpack.get("folder_name")
            if folder and f"subpacks/{folder}/" not in "\n".join(names):
                print(f"WARN: declared subpack folder not found: {folder}")

        json_names = [n for n in names if n.lower().endswith(".json")]
        json_errors = []
        parsed = {}
        for name in json_names:
            try:
                parsed[name] = json.loads(archive.read(name).decode("utf-8-sig"))
            except Exception as exc:
                json_errors.append((name, str(exc)))

        if json_errors:
            print(f"FAIL: {len(json_errors)} JSON files are invalid")
            for name, error in json_errors:
                print(f"  {name}: {error}")
        else:
            print(f"PASS: {len(json_names)} JSON files parse")

        image_names = [n for n in names if n.lower().endswith((".png", ".tga"))]
        image_errors = []
        if Image is not None:
            for name in image_names:
                try:
                    import io
                    with Image.open(io.BytesIO(archive.read(name))) as image:
                        image.verify()
                except Exception as exc:
                    image_errors.append((name, str(exc)))
            if image_errors:
                print(f"FAIL: {len(image_errors)} images failed to decode")
                for name, error in image_errors[:30]:
                    print(f"  {name}: {error}")
            else:
                print(f"PASS: {len(image_names)} PNG/TGA images decode")
        else:
            print("SKIP: Pillow is not installed; image decoding was not tested")

        unresolved = []
        for subpack in subpacks:
            folder = subpack.get("folder_name")
            texture_root = f"subpacks/{folder}/textures/"
            assets = {
                PurePosixPath(n).stem
                for n in names
                if n.startswith(texture_root)
                and PurePosixPath(n).suffix.lower() in {".png", ".tga", ".jpg", ".jpeg"}
            }
            prefix = f"subpacks/{folder}/textures/"
            for name, definition in parsed.items():
                if not name.startswith(prefix) or not name.endswith(".texture_set.json"):
                    continue
                texture_set = definition.get("minecraft:texture_set", {})
                for layer in (
                    "color", "normal", "heightmap",
                    "metalness_emissive_roughness",
                    "metalness_emissive_roughness_subsurface",
                ):
                    value = texture_set.get(layer)
                    if isinstance(value, str) and value not in assets:
                        unresolved.append((name, layer, value))

        print(f"INFO: archive files: {len(names)}")
        print(f"INFO: subpacks declared: {len(subpacks)}")
        print(f"INFO: texture-set references without a local basename match: {len(unresolved)}")
        for name, layer, value in unresolved[:50]:
            print(f"  WARN: {name} -> {layer}={value}")

        return 1 if json_errors or image_errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]) if len(sys.argv) == 2 else 2)
