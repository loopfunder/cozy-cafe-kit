#!/usr/bin/env python3
"""
Deterministic 1K procedural PBR texture generator for cozy-cafe-kit.
Generates 16 cohesive warm wood, brass, matte ceramic, linen, terracotta, leather,
slate, glass, foliage, marble, pastry, and warm amber glow 1024x1024 seamless JPEGs:
  - <name>_albedo.jpg (sRGB)
  - <name>_mr.jpg (Linear: R=AO, G=Roughness, B=Metallic)
  - <name>_normal.jpg (Linear OpenGL tangent-space normal)
Writes kit/materials/manifest.json with exact SHA-256 hashes of all texture files.
"""

import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MAT_DIR = ROOT / "kit" / "materials"
SIZE = 1024


def tileable_noise(size: int, freq: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    grid = rng.random((freq, freq), dtype=np.float32)
    y = np.linspace(0, freq, size, endpoint=False, dtype=np.float32)
    x = np.linspace(0, freq, size, endpoint=False, dtype=np.float32)
    yi = np.floor(y).astype(np.int32)
    xi = np.floor(x).astype(np.int32)
    yf = y - yi
    xf = x - xi
    u = xf * xf * xf * (xf * (xf * 6.0 - 15.0) + 10.0)
    v = yf * yf * yf * (yf * (yf * 6.0 - 15.0) + 10.0)

    x0 = xi % freq
    x1 = (xi + 1) % freq
    y0 = yi % freq
    y1 = (yi + 1) % freq

    g00 = grid[np.ix_(y0, x0)]
    g10 = grid[np.ix_(y0, x1)]
    g01 = grid[np.ix_(y1, x0)]
    g11 = grid[np.ix_(y1, x1)]

    nx0 = g00 * (1.0 - u[None, :]) + g10 * u[None, :]
    nx1 = g01 * (1.0 - u[None, :]) + g11 * u[None, :]
    return nx0 * (1.0 - v[:, None]) + nx1 * v[:, None]


def fbm(size: int, base_freq: int, octaves: int, seed: int, persistence: float = 0.5) -> np.ndarray:
    total = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    freq = base_freq
    for i in range(octaves):
        total += amp * tileable_noise(size, min(freq, size // 2), seed + i * 97)
        norm += amp
        amp *= persistence
        freq *= 2
    return total / norm


def aniso_fbm(size: int, fx: int, fy: int, octaves: int, seed: int) -> np.ndarray:
    total = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    for i in range(octaves):
        rng = np.random.default_rng(seed + i * 131)
        gx = max(2, min(fx * (2 ** i), size // 2))
        gy = max(2, min(fy * (2 ** i), size // 2))
        grid = rng.random((gy, gx), dtype=np.float32)
        y = np.linspace(0, gy, size, endpoint=False, dtype=np.float32)
        x = np.linspace(0, gx, size, endpoint=False, dtype=np.float32)
        yi = np.floor(y).astype(np.int32)
        xi = np.floor(x).astype(np.int32)
        yf = y - yi
        xf = x - xi
        u = xf * xf * (3.0 - 2.0 * xf)
        v = yf * yf * (3.0 - 2.0 * yf)
        g00 = grid[np.ix_(yi % gy, xi % gx)]
        g10 = grid[np.ix_(yi % gy, (xi + 1) % gx)]
        g01 = grid[np.ix_((yi + 1) % gy, xi % gx)]
        g11 = grid[np.ix_((yi + 1) % gy, (xi + 1) % gx)]
        nx0 = g00 * (1.0 - u[None, :]) + g10 * u[None, :]
        nx1 = g01 * (1.0 - u[None, :]) + g11 * u[None, :]
        total += amp * (nx0 * (1.0 - v[:, None]) + nx1 * v[:, None])
        norm += amp
        amp *= 0.55
    return total / norm


def height_to_normal(height: np.ndarray, strength: float = 2.2) -> np.ndarray:
    h = height.astype(np.float32)
    dx = (
        np.roll(np.roll(h, -1, axis=1), -1, axis=0)
        + 2.0 * np.roll(h, -1, axis=1)
        + np.roll(np.roll(h, -1, axis=1), 1, axis=0)
        - np.roll(np.roll(h, 1, axis=1), -1, axis=0)
        - 2.0 * np.roll(h, 1, axis=1)
        - np.roll(np.roll(h, 1, axis=1), 1, axis=0)
    ) * (strength * 0.25)
    dy = (
        np.roll(np.roll(h, -1, axis=0), -1, axis=1)
        + 2.0 * np.roll(h, -1, axis=0)
        + np.roll(np.roll(h, -1, axis=0), 1, axis=1)
        - np.roll(np.roll(h, 1, axis=0), -1, axis=1)
        - 2.0 * np.roll(h, 1, axis=0)
        - np.roll(np.roll(h, 1, axis=0), 1, axis=1)
    ) * (strength * 0.25)
    nx = -dx
    ny = dy
    nz = np.ones_like(h)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack([(nx * inv_len) * 0.5 + 0.5, (ny * inv_len) * 0.5 + 0.5, (nz * inv_len) * 0.5 + 0.5], axis=-1)
    return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)


def pack_mr(ao: np.ndarray, rough: np.ndarray, metal: np.ndarray) -> np.ndarray:
    rgb = np.stack([np.clip(ao, 0.0, 1.0), np.clip(rough, 0.0, 1.0), np.clip(metal, 0.0, 1.0)], axis=-1)
    return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)


def lerp_rgb(c0, c1, t):
    t3 = np.clip(t, 0.0, 1.0)[..., None]
    a = np.array(c0, dtype=np.float32)
    b = np.array(c1, dtype=np.float32)
    return np.clip(np.round((a * (1.0 - t3) + b * t3) * 255.0), 0, 255).astype(np.uint8)


def _coords(size: int):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / float(size)
    return xx, yy


def make_wood(seed: int, dark_col, light_col, rough_lo: float, rough_hi: float, planks: int = 6):
    xx, yy = _coords(SIZE)
    warp = fbm(SIZE, 4, 4, seed) * 0.28 + aniso_fbm(SIZE, 3, 18, 3, seed + 11) * 0.14
    rings = np.sin((xx * 18.0 + warp * 12.0) * 2.0 * np.pi) * 0.5 + 0.5
    fibers = aniso_fbm(SIZE, 32, 4, 4, seed + 23)
    plank_idx = np.floor(xx * planks).astype(np.int32)
    rng = np.random.default_rng(seed + 41)
    plank_tone = rng.uniform(-0.08, 0.08, planks).astype(np.float32)[plank_idx]
    seam_x = np.abs(((xx * planks) % 1.0) - 0.5) * 2.0
    seam = np.clip((seam_x - 0.965) / 0.035, 0.0, 1.0)
    grain = np.clip(rings * 0.55 + fibers * 0.45 + plank_tone - seam * 0.55, 0.0, 1.0)
    albedo = lerp_rgb(dark_col, light_col, grain)
    ao = 1.0 - seam * 0.45 - (1.0 - fibers) * 0.08
    rough = rough_lo + (1.0 - grain) * (rough_hi - rough_lo) + seam * 0.15
    metal = np.zeros_like(rough)
    height = grain * 0.6 + fibers * 0.4 - seam * 0.7
    return albedo, pack_mr(ao, rough, metal), height_to_normal(height, 2.0)


def make_metal(seed: int, dark_col, light_col, rough_lo: float, rough_hi: float, metallic_val: float, brush_fx=6, brush_fy=48):
    brush = aniso_fbm(SIZE, brush_fx, brush_fy, 4, seed)
    mottle = fbm(SIZE, 6, 4, seed + 19)
    t = np.clip(brush * 0.65 + mottle * 0.35, 0.0, 1.0)
    albedo = lerp_rgb(dark_col, light_col, t)
    ao = 0.88 + t * 0.12
    rough = rough_lo + (1.0 - t) * (rough_hi - rough_lo)
    metal = np.full_like(rough, metallic_val)
    height = brush * 0.7 + mottle * 0.3
    return albedo, pack_mr(ao, rough, metal), height_to_normal(height, 1.2)


def make_ceramic(seed: int, c0, c1, rough_lo: float, rough_hi: float, speckle: float = 0.08):
    base = fbm(SIZE, 6, 4, seed)
    micro = fbm(SIZE, 48, 3, seed + 31)
    speck = (tileable_noise(SIZE, 96, seed + 59) > 0.94).astype(np.float32) * speckle
    t = np.clip(base * 0.7 + micro * 0.3 - speck, 0.0, 1.0)
    albedo = lerp_rgb(c0, c1, t)
    ao = 0.92 + base * 0.08
    rough = rough_lo + (1.0 - micro) * (rough_hi - rough_lo) + speck * 0.25
    metal = np.zeros_like(rough)
    height = base * 0.4 + micro * 0.6 - speck * 0.4
    return albedo, pack_mr(ao, rough, metal), height_to_normal(height, 1.1)


def make_woven(seed: int, c0, c1, freq: int, rough_lo: float, rough_hi: float, bump: float = 2.4):
    xx, yy = _coords(SIZE)
    wx = np.sin(xx * freq * 2.0 * np.pi) * 0.5 + 0.5
    wy = np.sin(yy * freq * 2.0 * np.pi) * 0.5 + 0.5
    checker = (((np.floor(xx * freq) + np.floor(yy * freq)) % 2.0) > 0.5).astype(np.float32)
    weave = checker * wx + (1.0 - checker) * wy
    noise = fbm(SIZE, 8, 4, seed)
    t = np.clip(weave * 0.55 + noise * 0.45, 0.0, 1.0)
    albedo = lerp_rgb(c0, c1, t)
    ao = 0.78 + weave * 0.22
    rough = rough_lo + (1.0 - weave) * (rough_hi - rough_lo)
    metal = np.zeros_like(rough)
    height = weave * 0.75 + noise * 0.25
    return albedo, pack_mr(ao, rough, metal), height_to_normal(height, bump)


def make_leather(seed: int):
    grain = fbm(SIZE, 28, 4, seed)
    creases = fbm(SIZE, 6, 4, seed + 17)
    t = np.clip(grain * 0.5 + creases * 0.5, 0.0, 1.0)
    albedo = lerp_rgb((0.20, 0.10, 0.055), (0.42, 0.22, 0.12), t)
    ao = 0.80 + creases * 0.20
    rough = 0.36 + (1.0 - t) * 0.26
    metal = np.zeros_like(rough)
    height = grain * 0.65 + creases * 0.35
    return albedo, pack_mr(ao, rough, metal), height_to_normal(height, 2.2)


def make_chalkboard(seed: int):
    slate = fbm(SIZE, 8, 4, seed)
    smudge = fbm(SIZE, 3, 4, seed + 29)
    chalk_dust = np.clip((smudge - 0.45) * 1.4, 0.0, 1.0) * 0.24
    t = np.clip(slate * 0.45 + chalk_dust, 0.0, 1.0)
    albedo = lerp_rgb((0.08, 0.095, 0.09), (0.24, 0.26, 0.25), t)
    ao = 0.90 + slate * 0.10
    rough = 0.78 + slate * 0.16
    metal = np.zeros_like(rough)
    return albedo, pack_mr(ao, rough, metal), height_to_normal(slate, 1.0)


def make_marble(seed: int):
    xx, yy = _coords(SIZE)
    warp = fbm(SIZE, 4, 5, seed)
    vein = np.abs(np.sin((xx * 3.0 + yy * 2.0 + warp * 3.2) * np.pi))
    vein_sharp = np.power(np.clip(vein, 0.0, 1.0), 0.22)
    fine = fbm(SIZE, 24, 3, seed + 43)
    t = np.clip(vein_sharp * 0.85 + fine * 0.15, 0.0, 1.0)
    albedo = lerp_rgb((0.56, 0.51, 0.45), (0.93, 0.90, 0.85), t)
    ao = 0.94 + t * 0.06
    rough = 0.18 + (1.0 - t) * 0.16
    metal = np.zeros_like(rough)
    height = t * 0.4 + fine * 0.6
    return albedo, pack_mr(ao, rough, metal), height_to_normal(height, 0.7)


def make_glass(seed: int):
    subtle = fbm(SIZE, 8, 3, seed)
    albedo = lerp_rgb((0.76, 0.83, 0.82), (0.88, 0.93, 0.92), subtle)
    ao = np.ones_like(subtle)
    rough = 0.05 + subtle * 0.04
    metal = np.full_like(subtle, 0.08)
    return albedo, pack_mr(ao, rough, metal), height_to_normal(subtle, 0.25)


def make_foliage(seed: int):
    xx, yy = _coords(SIZE)
    veins = np.abs(np.sin((xx * 10.0 + fbm(SIZE, 6, 3, seed) * 1.5) * np.pi))
    mottle = fbm(SIZE, 8, 4, seed + 19)
    t = np.clip(mottle * 0.65 + veins * 0.35, 0.0, 1.0)
    albedo = lerp_rgb((0.08, 0.20, 0.09), (0.23, 0.42, 0.19), t)
    ao = 0.84 + t * 0.16
    rough = 0.34 + (1.0 - t) * 0.24
    metal = np.zeros_like(rough)
    height = veins * 0.55 + mottle * 0.45
    return albedo, pack_mr(ao, rough, metal), height_to_normal(height, 1.6)


def make_pastry(seed: int):
    flake = aniso_fbm(SIZE, 12, 6, 4, seed)
    toast = fbm(SIZE, 5, 4, seed + 37)
    t = np.clip(flake * 0.5 + toast * 0.5, 0.0, 1.0)
    albedo = lerp_rgb((0.46, 0.23, 0.07), (0.85, 0.60, 0.26), t)
    ao = 0.82 + t * 0.18
    rough = 0.42 + (1.0 - t) * 0.28
    metal = np.zeros_like(rough)
    return albedo, pack_mr(ao, rough, metal), height_to_normal(flake * 0.7 + toast * 0.3, 2.0)


def make_amber_glow(seed: int):
    soft = fbm(SIZE, 6, 3, seed)
    albedo = lerp_rgb((0.96, 0.72, 0.32), (1.0, 0.89, 0.62), soft)
    ao = np.ones_like(soft)
    rough = 0.20 + soft * 0.10
    metal = np.zeros_like(soft)
    return albedo, pack_mr(ao, rough, metal), height_to_normal(soft, 0.3)


def make_awning_stripe(seed: int):
    xx, yy = _coords(SIZE)
    stripe = (np.floor(xx * 8.0) % 2.0) < 1.0
    weave = make_woven(seed, (0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 96, 0.76, 0.90, 1.8)
    w_t = weave[0][:, :, 0].astype(np.float32) / 255.0
    cream = lerp_rgb((0.80, 0.75, 0.66), (0.93, 0.89, 0.81), w_t)
    forest = lerp_rgb((0.12, 0.26, 0.19), (0.20, 0.38, 0.29), w_t)
    albedo = np.where(stripe[:, :, None], forest, cream)
    return albedo, weave[1], weave[2]


MATERIALS = [
    ("warm_walnut_wood", "Rich honey-walnut wood planks and furniture grain", {}, lambda: make_wood(101, (0.16, 0.085, 0.045), (0.38, 0.22, 0.115), 0.36, 0.56, 6)),
    ("aged_oak_wood", "Warm toasted oak for wainscoting, easels, and bentwood", {}, lambda: make_wood(102, (0.36, 0.23, 0.12), (0.64, 0.46, 0.27), 0.42, 0.62, 8)),
    ("brushed_brass", "Satin-polished warm brass for espresso trim, barstools, and lamps", {}, lambda: make_metal(103, (0.64, 0.47, 0.18), (0.88, 0.70, 0.32), 0.18, 0.32, 0.94, 8, 56)),
    ("dark_espresso_iron", "Oil-rubbed dark iron for bistro bases, mullions, and hardware", {}, lambda: make_metal(104, (0.09, 0.085, 0.082), (0.19, 0.18, 0.175), 0.38, 0.56, 0.86, 16, 16)),
    ("matte_cream_ceramic", "Warm stoneware cream ceramic for cups, saucers, and counter tiles", {"clearcoat": 0.35, "clearcoat_roughness": 0.14}, lambda: make_ceramic(105, (0.80, 0.75, 0.67), (0.94, 0.90, 0.84), 0.22, 0.34, 0.07)),
    ("terracotta_clay", "Sun-baked terracotta clay for planters and accent stoneware", {}, lambda: make_ceramic(106, (0.50, 0.22, 0.13), (0.72, 0.36, 0.22), 0.66, 0.82, 0.06)),
    ("sage_glazed_ceramic", "Muted sage-green glazed ceramic for mugs, planters, and accents", {"clearcoat": 0.45, "clearcoat_roughness": 0.12}, lambda: make_ceramic(107, (0.34, 0.44, 0.36), (0.52, 0.63, 0.53), 0.20, 0.32, 0.05)),
    ("espresso_leather", "Cognac tufted leather upholstery for cafe booth benches and stools", {}, lambda: make_leather(108)),
    ("woven_linen", "Warm oatmeal woven linen for napkins, cushions, and fabric shades", {}, lambda: make_woven(109, (0.72, 0.66, 0.56), (0.88, 0.83, 0.74), 96, 0.76, 0.92, 1.8)),
    ("burlap_jute", "Coarse woven coffee-bean burlap sack fabric", {}, lambda: make_woven(110, (0.42, 0.31, 0.19), (0.64, 0.50, 0.33), 64, 0.84, 0.96, 3.0)),
    ("chalkboard_slate", "Matte charcoal chalkboard slate with light chalk dust", {}, lambda: make_chalkboard(111)),
    ("clear_cafe_glass", "Clear reflective display glass for pastry cases, carafes, and globes", {"clearcoat": 0.85, "clearcoat_roughness": 0.04, "alpha": 0.16}, lambda: make_glass(112)),
    ("botanical_foliage", "Rich indoor cafe botanical foliage for monstera and pothos leaves", {}, lambda: make_foliage(113)),
    ("warm_amber_glow", "Warm tungsten filament and illuminated cafe sign glow", {"emissive_color": [1.0, 0.74, 0.34], "emissive_strength": 3.2}, lambda: make_amber_glow(114)),
    ("baked_pastry_crust", "Golden-brown flaky croissant, muffin, and latte crema tone", {}, lambda: make_pastry(115)),
    ("marble_countertop", "Honed cream Carrara marble with warm veining for counters and tables", {"clearcoat": 0.3, "clearcoat_roughness": 0.12}, lambda: make_marble(116)),
    ("awning_stripe_canvas", "Forest-green and cream striped woven cafe storefront awning canvas", {}, lambda: make_awning_stripe(117)),
]


def save_jpeg(arr: np.ndarray, path: Path, quality: int = 82) -> dict:
    img = Image.fromarray(arr, mode="RGB")
    img.save(path, format="JPEG", quality=quality, optimize=True)
    raw = path.read_bytes()
    return {
        "file": path.name,
        "width": SIZE,
        "height": SIZE,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def main():
    MAT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema": "loopfunder-pbr-manifest-v1",
        "kit": "cozy-cafe-kit",
        "resolution": SIZE,
        "materials": {},
        "allowed_sha256": {},
    }
    for name, desc, props, fn in MATERIALS:
        albedo, mr, normal = fn()
        a_meta = save_jpeg(albedo, MAT_DIR / f"{name}_albedo.jpg", quality=82)
        m_meta = save_jpeg(mr, MAT_DIR / f"{name}_mr.jpg", quality=84)
        n_meta = save_jpeg(normal, MAT_DIR / f"{name}_normal.jpg", quality=84)
        manifest["materials"][name] = {
            "description": desc,
            "properties": props,
            "textures": {
                "albedo": a_meta,
                "metallic_roughness": m_meta,
                "normal": n_meta,
            },
        }
        for kind, meta in (("albedo", a_meta), ("metallic_roughness", m_meta), ("normal", n_meta)):
            manifest["allowed_sha256"][meta["sha256"]] = f"{name}:{kind}"
        print(f"Generated 1K PBR: {name} ({(a_meta['bytes']+m_meta['bytes']+n_meta['bytes'])//1024} KiB total)")

    manifest_path = MAT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {manifest_path} ({len(manifest['materials'])} materials, {len(manifest['allowed_sha256'])} textures)")


if __name__ == "__main__":
    main()
