# Cozy Cafe Kit for Godot 4

Open a furnished corner cafe built from 30 CC0-1.0 pieces. The example uses 48 placements, including all 12 floor slabs. It starts with a view of the whole room.

## Open the scene

1. In the full kit, keep this folder at `starters/godot4/` beside the kit’s top-level `parts/` tree. For a standalone starter, copy the kit’s `parts/` directory into `assets/parts/` inside this project. The first model should be at `assets/parts/c001/part.glb`. The loader also accepts self-contained `part.gltf` files.
2. In Godot 4.3 or later, choose **Import**, select `project.godot`, and wait for any local model imports to finish. The project uses Forward+.
3. Press **F5**. The Output panel reports 48 instances when every piece loads. If it reports fewer, check the missing IDs and make sure the copied folder is not nested twice.

| Control | Action |
| --- | --- |
| Hold the right mouse button and drag | Look around |
| W, A, S, D | Fly around the room |
| Q, E | Descend or rise |
| Home | Restore the full-room camera and resume automatic framing on resize |

The camera flies freely through the scenery. It does not simulate a player body.

## Edit the cafe

- `cafe_layout.json` holds metre positions and rotations about the vertical Y axis. Positive yaw and Z use the same convention as the Three.js starter.
- `scripts/cafe_kit_loader.gd` places the models under `PropsRoot`. With **Generate Trimesh Colliders** enabled, the supplied layout creates 351 static collision shapes. Repeated props share mesh resources.
- `scripts/cafe_cutaway.gd` builds a separate visual shell under `CafeCutaway`. The window and door openings follow the Z positions of `c021` and `c022`. The pendant and planter arms follow `c010` and `c019`. Leave both opening entries in the layout to keep the shell. The architecture and display base add no collision shapes.
- `scenes/main.tscn` contains the sun, two warm fill lights, environment and camera. `scripts/free_cam.gd` sets the opening view and controls.

The small starter archive includes the project and licence files. Obtain the models from the full Cozy Cafe Kit. The assets are CC0-1.0 and the code is Apache-2.0.
