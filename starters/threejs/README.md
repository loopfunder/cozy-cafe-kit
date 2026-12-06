# Cozy Cafe Kit — Three.js Starter

Ready-to-run Three.js scene assembling all 30 CC0-1.0 Cozy Cafe Kit props (`c001`–`c030`) with orbit + WASD stroll controls, click-to-inspect prop picking, warm lighting, and daytime/evening atmosphere toggle.

## Quick Start

```bash
npm install
npm run dev
```

Or serve this folder with any static HTTP server (`npx serve .` or `python3 -m http.server`). If local `../../parts/` files are absent, the loader automatically streams `.glb` files directly from `https://loopfunder.github.io/cozy-cafe-kit/parts/`.

## Files
- `index.html` — self-contained import-map HTML shell & HUD
- `main.js` — Three.js scene loader, PBR shadows, WASD walk, click picker
- `cafe-layout.json` — real-world meter placement table for all 30 props
- `package.json` — optional Vite dev/build setup
