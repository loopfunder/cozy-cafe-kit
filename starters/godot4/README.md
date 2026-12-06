# Cozy Cafe Kit — Godot 4 Starter

Ready-to-run Godot 4.3+ starter project that loads all 30 CC0-1.0 Cozy Cafe Kit props (`c001`–`c030`) into an illuminated, walkable corner cafe scene with automatic trimesh collision generation.

## Quick Start
1. Copy the release `parts/` folder (containing `c001/part.glb` through `c030/part.glb`) into `starters/godot4/assets/parts/` (or open directly inside the extracted full release zip).
2. Open Godot 4.3+, click **Import**, and select `project.godot`.
3. Press **F5** to launch `scenes/main.tscn`. Hold **Right-Mouse** to look and use **WASD / Q / E** to explore the cafe.

## Files
- `project.godot` — Godot 4.3+ Forward Plus configuration with MSAA and 4K shadows
- `scenes/main.tscn` — warm cafe environment, sun light, pendant OmniLights, camera, and loader node
- `scripts/cafe_kit_loader.gd` — parses `cafe_layout.json`, instantiates all 30 props, builds colliders
- `scripts/free_cam.gd` — WASD + mouse-look walkthrough camera
- `cafe_layout.json` — real-world meter placement table for all 30 props
