# Cozy Cafe Kit — Unity URP Starter

Drop-in Unity 2022.3 LTS / Unity 6 URP starter that loads all 30 CC0-1.0 Cozy Cafe Kit props (`c001`–`c030`) into one cohesive lit corner cafe with colliders and orbit/WASD exploration.

## 1-Minute Setup (URP + glTFast)
1. Create or open a **Unity URP (3D)** project.
2. In **Window → Package Manager → + → Add package by name**, install **`com.unity.cloud.gltfast`** (official Unity glTF 2.0 importer supporting Metallic-Roughness PBR + Normal + Emissive + Clearcoat).
3. Copy this `starters/unity/` folder into `Assets/CozyCafeStarter/`.
4. Copy only the 30 GLBs into matching subfolders, from `Assets/Resources/CozyCafeKit/c001/part.glb` through `c030/part.glb`. Keep the sibling `.gltf` and `.json` files out of Resources so each prop has a unique resource path.
5. Create an empty GameObject named `CafeScene` and attach `CafeKitLoader.cs`. Attach `CafeOrbitCamera.cs` to `Main Camera`.
6. Press **Play** (or right-click `CafeKitLoader` → **Build Cozy Cafe Scene** in the Editor) to place 48 instances of the 30 props at real-world scale. Play keeps an existing `CozyCafeSceneRoot`. To rebuild from a changed layout, remove that generated root first.

## URP Lighting Recommendations
- **Directional Light**: Warm golden afternoon (`#FFE3B8`), intensity `2.0`, Soft Shadows, rotation `(38, 125, 0)`.
- **Environment Lighting**: Gradient Sky (`#2B2420` sky, `#4D392A` equator, `#1A1411` ground).
- **Post-Processing Volume**: ACES Tonemapping + subtle Bloom (Threshold `1.1`, Intensity `0.25`) so the pendant globe lamps, wall sconces, and illuminated OPEN sign glow warmly!
