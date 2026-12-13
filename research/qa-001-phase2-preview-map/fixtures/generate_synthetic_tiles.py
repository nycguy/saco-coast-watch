#!/usr/bin/env python3
"""Generate deterministic, clearly labelled synthetic map tile fixtures.

The generated PNGs are test inputs only. They contain no geography and are
never copied into an operational or hosted artifact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


COLORS = {
    "streets": (42, 134, 197),
    "imagery": (53, 154, 91),
    "topo": (198, 132, 42),
}


def tile_bytes(provider: str, x: int, y: int, z: int) -> bytes:
    image = Image.new("RGB", (256, 256), COLORS[provider])
    draw = ImageDraw.Draw(image)
    draw.rectangle((7, 7, 248, 248), outline=(255, 255, 255), width=4)
    draw.line((10, 224, 246, 32), fill=(255, 255, 255), width=5)
    draw.text((16, 18), "SYNTHETIC", fill=(255, 255, 255))
    draw.text((16, 48), f"{provider.upper()} z{z} x{x} y{y}", fill=(255, 255, 255))
    draw.text((16, 220), "NO GEOGRAPHY", fill=(255, 255, 255))
    from io import BytesIO

    output = BytesIO()
    image.save(output, format="PNG", optimize=False)
    return output.getvalue()


def generate(output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    files = {}
    for provider in COLORS:
        for z, x, y in ((12, 1200, 1500), (12, 1201, 1500), (12, 1200, 1501), (12, 1201, 1501)):
            name = f"{provider}-z{z}-x{x}-y{y}.png"
            data = tile_bytes(provider, x, y, z)
            path = output / name
            path.write_bytes(data)
            files[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    manifest = {
        "schema_version": 1,
        "fixture_id": "qa001-notify004-phase2-synthetic-map-v1",
        "rights": "synthetic_only",
        "geographic_inference": False,
        "files": files,
    }
    encoded = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    manifest["manifest_sha256"] = hashlib.sha256(encoded.encode()).hexdigest()
    (output / "fixture-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(generate(args.output), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
