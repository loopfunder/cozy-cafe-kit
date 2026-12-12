# Cozy Cafe Kit for Unity URP

Open a corner café with a striped awning, arched storefront and overhead fittings. The starter arranges 48 instances of the 30 credited CC0 props. The room uses metres, three warm point lights and a 42° orbit camera that backs up on narrow screens.

## Assemble the café

1. Start a Unity URP 3D project with a Main Camera and a Directional Light. Use Linear colour. The starter was tested in Unity 2022.3.13f1 with Universal Render Pipeline 14.0.9 and glTFast 6.13.1.
2. In Package Manager, choose **Add package by name** and enter `com.unity.cloud.gltfast`. Import the models after URP and glTFast are active.
3. Copy this folder's `Scripts` and `Resources` into `Assets/CozyCafeStarter/`. The layout belongs at `Assets/CozyCafeStarter/Resources/cafe_layout.json`.
4. Get the models from the full Cozy Cafe Kit. Copy only the 30 GLBs, keeping each ID folder. The first file belongs at `Assets/Resources/CozyCafeKit/c001/part.glb` and the last at `Assets/Resources/CozyCafeKit/c030/part.glb`. Keep the sibling glTF and JSON files out of Resources so Unity resolves a single prefab per prop.
5. Create an empty GameObject named `CafeScene` at the origin with default rotation and scale. Attach `CafeKitLoader`. Attach `CafeOrbitCamera` to the perspective Main Camera.
6. Press **Play**. Drag with either mouse button to orbit, scroll to move closer or farther away and use **WASD** to pan. The camera uses the Input System when enabled and otherwise supports the legacy Input Manager.

## Edit the room

To assemble in the Editor, use **Build Cozy Cafe Scene** in the loader's component menu. Entering Play or choosing Build again reuses the existing `CozyCafeSceneRoot`. To apply a different layout or loader options, remove that generated root first. Save any manual edits you need before removing it.

- **Add Cutaway** builds a separate display mesh on the generated root. It adds the storefront, supporting walls, window light, plinth and studio background. It follows the supplied window, door, pendant and planter positions. Disable it for a custom building.
- **Add Mesh Colliders** applies to the actual imported props. The presentation mesh is visual scenery.
- **Spawn Warm Cafe Lights** places the bar, booth and window lights. The loader leaves your scene's sun and environment unchanged.
- **Fit Narrow Screens** adapts the opening distance to the camera aspect ratio. **Smooth Edges** enables URP post-processing with SMAA on the orbit camera.

The loader converts the shared layout to Unity's coordinate system and accounts for glTFast's reflected X axis. Keep the original layout coordinates when editing.

## Lighting

The default Unity scene's sun and sky work with the three supplied lamps. For an optional afternoon look, use a soft-shadow Directional Light with rotation `(30.66, 70.20, 0)`, colour `#FFDEB6` and intensity `1.65`. Choose Gradient environment lighting with sky `#E8F2FF`, equator `#D6D1BE` and ground `#94806F`. In a Global Volume, select ACES tonemapping and Bloom with threshold `1.1` and intensity `0.12`. Keep camera post-processing enabled.

## Credits

The original models retain their maker credits in the full kit's `CREDITS.txt` and `catalog.json`. The display scenery adapts this project's Three.js cutaway and Blender staging. See `LICENSE-ASSETS` for the CC0 assets and `LICENSE` for the starter code.
