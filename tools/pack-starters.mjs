#!/usr/bin/env node
// Packs 1-click starter template zips under starters/ for the live Pages site:
//   starters/cozy-cafe-threejs-starter.zip
//   starters/cozy-cafe-godot4-starter.zip
//   starters/cozy-cafe-unity-starter.zip
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { writeZip } from './remix/build-release.mjs';

const ROOT = resolve(fileURLToPath(new URL('..', import.meta.url)));

function walk(dir, prefix = '') {
  const out = [];
  for (const name of readdirSync(dir).sort()) {
    const abs = join(dir, name);
    const rel = prefix ? `${prefix}/${name}` : name;
    if (statSync(abs).isDirectory()) out.push(...walk(abs, rel));
    else out.push({ rel, abs });
  }
  return out;
}

for (const engine of ['threejs', 'godot4', 'unity']) {
  const srcDir = join(ROOT, 'starters', engine);
  if (!existsSync(srcDir)) throw new Error(`Missing ${srcDir}`);
  const folderName = `cozy-cafe-${engine}-starter`;
  const files = walk(srcDir).map(({ rel, abs }) => ({
    name: `${folderName}/${rel}`,
    data: readFileSync(abs),
  }));
  for (const lic of ['LICENSE', 'LICENSE-ASSETS']) {
    const p = join(ROOT, lic);
    if (existsSync(p)) files.push({ name: `${folderName}/${lic}`, data: readFileSync(p) });
  }
  const zipBuf = writeZip(files);
  const outPath = join(ROOT, 'starters', `${folderName}.zip`);
  writeFileSync(outPath, zipBuf);
  console.log(`STARTER_ZIP ${outPath} (${zipBuf.length} bytes, ${files.length} files)`);
}
