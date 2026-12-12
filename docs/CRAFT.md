# Furnishing the café

An espresso machine anchors the counter. A wooden scoop rests among the beans. A chalkboard gives the people outside a reason to come in. Each prop should tell you something about the person who last touched it.

Both columns come from a fresh import of the embedded glTF into Blender. Open a render to inspect the full image. The files use the same camera angle, stage and light positions, with each prop fitted to the frame.

## Give the barista controls

Start at the distance of a customer across the counter. You can distinguish the two group heads and read the dials as gauges. Move closer to see the individual keys, steam vents and two cup handles.

| Original | Revision |
| --- | --- |
| ![Espresso machine with blank dials and a plain wood side](studies/c001-before.jpg) | ![Espresso machine with pressure needles, keys, handled cups and a side vent](studies/c001-after.jpg) |

[Commercial Espresso Machine](../parts/c001/) by &#126;cafe-kit-artisan · CC0-1.0 · [Original file](https://github.com/loopfunder/cozy-cafe-kit/blob/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c001/part.gltf)

## Show how the beans are served

Follow the rolled lip around the opening. The beans make an uneven mound inside it. Grooves catch the light while the scoop cuts across the repetition. The stamped lettering follows the curve of the sack.

| Original | Revision |
| --- | --- |
| ![Sack with a few coffee beans on a smooth mound](studies/c029-before.jpg) | ![Woven sack filled with grooved coffee beans and a small wooden scoop](studies/c029-after.jpg) |

[Coffee Bean Burlap Sack](../parts/c029/) by &#126;cafe-kit-artisan · CC0-1.0 · [Original file](https://github.com/loopfunder/cozy-cafe-kit/blob/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c029/part.gltf)

## Read the menu from the pavement

Check both faces. The narrow strip of wood needs to support the legs when the frame is open. The cup, prices and words should still separate into clear shapes at this size.

| Original | Revision |
| --- | --- |
| ![Plain chalkboard on a wood easel](studies/c005-before.jpg) | ![Legible drinks menu with a chalk cup and braced wooden legs](studies/c005-after.jpg) |

[Chalkboard Menu Easel](../parts/c005/) by &#126;cafe-kit-artisan · CC0-1.0 · [Original file](https://github.com/loopfunder/cozy-cafe-kit/blob/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c005/part.gltf)

## Review this project

1. Place a prop beside its nearest neighbour in the kit. Check the working height, clearance for fingers, ground contact and the direction of the grain.
2. Orbit the back and underside. Follow the fasteners, supports, handles and cables to the parts they connect. Check the silhouette again at the size it will occupy in the game.
3. Export twice in clean Blender sessions and compare the files. Run `python3 tools/test_bevel_determinism.py` to check the shared bevel operation.
4. Run `node tools/desk-check/local.mjs parts/c001` with the slot you edited. Use `npm run formats` to export GLB and USDZ, reopen them in Blender and check scale, faces and textures.

## Original contributions

The Loopfunder team refined the 30 counter, seating and storefront models in the Cozy Cafe Kit, including their build scripts and the shared bevel operation. The original makers retain their credits. The paired renders above show these modifications under the same lighting.

| Original | Maker | Licence |
| --- | --- | --- |
| [c001 · Commercial Espresso Machine](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c001) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c002 · Burr Coffee Grinder](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c002) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c003 · Glass Pastry Display Case](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c003) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c004 · L-Shaped Espresso Counter](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c004) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c005 · Chalkboard Menu Easel](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c005) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c006 · Round Bistro Table](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c006) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c007 · Bentwood Cafe Chair](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c007) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c008 · Tufted Booth Bench](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c008) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c009 · Brass Barstool](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c009) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c010 · Pendant Globe Lamp](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c010) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c011 · Warm Wall Sconce](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c011) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c012 · Ceramic Espresso Cup and Saucer](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c012) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c013 · Latte Art Mug](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c013) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c014 · Pour-Over Carafe](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c014) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c015 · Croissant and Muffin Tray](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c015) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c016 · Vintage Brass Cash Register](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c016) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c017 · Wooden Bookshelf Wall Unit](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c017) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c018 · Potted Monstera Plant](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c018) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c019 · Hanging Pothos Planter](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c019) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c020 · Striped Cafe Storefront Awning](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c020) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c021 · Arched Paned Window Frame](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c021) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c022 · Paneled Cafe Door](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c022) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c023 · Checkered Floor Tile Slab](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c023) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c024 · Wainscoting Wall Panel](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c024) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c025 · Outdoor Bistro Chalkboard](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c025) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c026 · Napkin and Sugar Caddy](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c026) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c027 · Vintage Wall Clock](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c027) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c028 · Warm Illuminated Open Sign](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c028) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c029 · Coffee Bean Burlap Sack](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c029) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [c030 · Wooden Coat Rack](https://github.com/loopfunder/cozy-cafe-kit/tree/6a060fb3b41fba39fbfc81ae251856eaba044ef6/parts/c030) | &#126;cafe-kit-artisan | [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
