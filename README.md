# Cozy Cafe Kit — 30-Piece CC0 Game-Jam Starter Kit

A cohesive 30-piece public-domain (`CC0-1.0`) 3D cozy cafe prop kit built deterministically in Blender 5.3.0 with a shared 17-material 1K PBR library (`kit/materials/manifest.json`), full `.gltf` + `.glb` + `.usdz` exports, and ready-to-run **Three.js**, **Godot 4**, and **Unity URP** starter templates.

- **Interactive room and starter downloads** https://loopfunder.github.io/cozy-cafe-kit/
- **Project board:** https://loopfunder.com/help-build/cozy-cafe-kit
- **Machine-readable catalog:** https://loopfunder.github.io/cozy-cafe-kit/catalog.json

[**Furnishing the café**](docs/CRAFT.md) compares three props and shows what to check when making a new one.

[**Before the doors open**](docs/SCENE.md) · 30 models in one scene, with maker credits and original files.

## What Is Included

### 30 Cohesive Cafe Props (`c001`–`c030`)
All props are modeled to real-world meter scale, grounded at `y = 0` (`+Y` up in glTF/GLB/USDZ), with `>= 32` radial segments, beveled edges, weighted smooth normals, and seamless 1024×1024 PBR maps (albedo, packed AO/roughness/metallic, OpenGL normal):

- **Espresso Bar & Countertop:** `c001` Commercial Espresso Machine, `c002` Burr Coffee Grinder, `c003` Glass Pastry Display Case, `c004` L-Shaped Espresso Counter, `c012` Ceramic Espresso Cup and Saucer, `c013` Latte Art Mug, `c014` Pour-Over Carafe, `c015` Croissant and Muffin Tray, `c016` Vintage Brass Cash Register, `c026` Napkin and Sugar Caddy
- **Seating & Tables:** `c006` Round Bistro Table, `c007` Bentwood Cafe Chair, `c008` Tufted Booth Bench, `c009` Brass Barstool
- **Lighting & Signage:** `c005` Chalkboard Menu Easel, `c010` Pendant Globe Lamp, `c011` Warm Wall Sconce, `c025` Outdoor Bistro Chalkboard, `c027` Vintage Wall Clock, `c028` Warm Illuminated Open Sign
- **Architecture, Greenery & Decor:** `c017` Wooden Bookshelf Wall Unit, `c018` Potted Monstera Plant, `c019` Hanging Pothos Planter, `c020` Striped Cafe Storefront Awning, `c021` Arched Paned Window Frame, `c022` Paneled Cafe Door, `c023` Checkered Floor Tile Slab, `c024` Wainscoting Wall Panel, `c029` Coffee Bean Burlap Sack, `c030` Wooden Coat Rack

### Open the room

The scene uses 48 placements of 30 props. Each engine adds the same cutaway wall, plinth, window and overhead supports. The standalone template ZIPs contain code and layout files. Use the full kit for the models.

| Engine | Opening view | First step |
| --- | --- | --- |
| [Three.js](starters/threejs/README.md) | [Browser](shots/starter-threejs.jpg) | Serve the extracted kit locally and open `starters/threejs/`. Three.js is included. |
| [Godot](starters/godot4/README.md) | [Godot 4.8](shots/starter-godot4.jpg) | Import `starters/godot4/project.godot` and press F5. |
| [Unity](starters/unity/README.md) | [Unity 2022.3 URP](shots/starter-unity.jpg) | Use glTFast to import the 30 GLBs into the Resources folders in the guide. |

## Rebuilding Any Prop Locally

A slot contains exactly `build.py`, `part.gltf` and `part.json`, together up to 8 MiB. Define `build_part()` or `build()` at the top level of the script and keep it within 64 KiB. Use a single-line title of 3–100 characters, `"licence": "CC0-1.0"` and `"attested_original": true` in the metadata.

```bash
blender --background --factory-startup --python-exit-code 1 \
  --python tools/build_part.py -- parts/c001 --out parts/c001/part.gltf
node tools/desk-check/local.mjs parts/c001
```

## Licences
- **3D assets & textures (`parts/`, `kit/materials/`):** `CC0-1.0` Public Domain (see `LICENSE-ASSETS`).
- **Build scripts, site, and engine starter code:** `Apache-2.0` (see `LICENSE`).
- **Three.js and bundled add-ons** retain their [MIT licence](starters/threejs/vendor/THREE-LICENSE.txt).
