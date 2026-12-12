import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { readZipEntries } from '../tools/remix/build-release.mjs';

const read = (path) => readFileSync(new URL('../' + path, import.meta.url));

for (const [engine, loader, layout] of [
  ['unity', 'Scripts/CafeKitLoader.cs', 'Resources/cafe_layout.json'],
  ['godot4', 'scripts/cafe_kit_loader.gd', 'cafe_layout.json'],
  ['threejs', 'main.js', 'cafe-layout.json'],
]) {
  test(`${engine} download has the current loader, instructions, layout and licences`, () => {
    const root = `cozy-cafe-${engine}-starter`;
    const entries = readZipEntries(read(`starters/${root}.zip`));
    const files = new Map(entries.map(({ name, data }) => [name, data]));
    assert.equal(files.size, entries.length);
    for (const path of [loader, 'README.md', layout, 'LICENSE', 'LICENSE-ASSETS']) {
      const expected = path === layout ? 'cafe-layout.json'
        : path.startsWith('LICENSE') ? path : `starters/${engine}/${path}`;
      const packed = files.get(`${root}/${path}`);
      assert.ok(packed && packed.equals(read(expected)), `repack ${expected} with node tools/pack-starters.mjs`);
    }
  });
}
