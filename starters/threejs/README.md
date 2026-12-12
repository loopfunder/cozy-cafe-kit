# Cozy Café · Three.js starter

Arrange 30 café props in 48 placements. Open the full room, approach the espresso bar or sit at the booth, then switch on the evening lights. The browser needs WebGL 2.

## Run offline

In the expanded **full kit**, run this command from the directory containing `parts/` and `starters/`.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Visit [the café](http://127.0.0.1:8000/starters/threejs/). The server exposes the models at `../../parts/` from the starter. A checkout containing only the self-contained glTF files also works.

For a **standalone starter**, copy the full kit’s `parts` folder alongside `index.html`. Keep the paths `parts/c001/part.glb` through `parts/c030/part.glb`, or the corresponding `part.gltf` files. Run the same command from that starter directory and open [the local page](http://127.0.0.1:8000/).

The viewer uses local scripts, fonts and models. If any models are missing, you can add them and choose **Retry local files**. **Load public props** explicitly fetches missing models from the [published café](https://loopfunder.github.io/cozy-cafe-kit/). The public versions can differ from those in your download.

## Explore and remix

- Drag to orbit. Scroll or pinch to zoom. Right-drag or use two fingers to pan. WASD moves parallel to the floor. **Full café** resets the camera.
- Click or tap a prop for its slot, title and licence. When embedded with `?embed=1`, the compact readout shows the slot and title. A same-origin parent receives `cozy-cafe-ready`, `cozy-cafe-error` or `cozy-cafe-select` in the message’s `type` field. Selection also includes an `id` such as `c001`. Check the event origin and iframe window before using it.
- Edit `cafe-layout.json` in metres, with +Y up and rotations in degrees. Reload after editing. The additional instances share the same model data. The walls, display base and lighting live in `main.js`.
- Vite is optional. In a separate starter copy with the copied models, use `npm install` and `npm run dev`. For a production build, run `npm run build` and copy `parts/` into `dist/` beside its generated `index.html` before serving it.

## Distribution

The kit’s props and textures are CC0-1.0. See `LICENSE-ASSETS` and the kit catalogue for the original makers. The starter code is Apache-2.0.

The included `vendor/three.js` contains Three.js 0.187.0, GLTFLoader, OrbitControls, RoomEnvironment and their required utilities under the [MIT licence](vendor/THREE-LICENSE.txt). Its banner carries the same notice. The runtime is bundled locally from the [published Three.js package](https://registry.npmjs.org/three/-/three-0.187.0.tgz). The Three.js authors retain their copyright.

To rebuild the optional dependency bundle in a separate copy, run `npm install` and `npm run vendor`. The entry file lists the exports used by the viewer. The build script uses esbuild 0.28.2, emits a minified ES module, and copies the original licence. Keep `node_modules/` and build outputs outside any distribution.
