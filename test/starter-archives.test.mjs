import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { readZipEntries } from '../tools/remix/build-release.mjs';

const root = new URL('../', import.meta.url);
const read = path => readFileSync(new URL(path, root));

function walk(folder, prefix = '') {
  const paths = [];
  for (const file of readdirSync(folder, { withFileTypes: true })) {
    const path = prefix + file.name;
    assert.ok(!file.name.startsWith('.') && !file.isSymbolicLink(), path);
    if (file.isDirectory()) paths.push(...walk(new URL(file.name + '/', folder), path + '/'));
    else {
      assert.ok(file.isFile(), path);
      paths.push(path);
    }
  }
  return paths;
}

for (const [engine, loader, layout] of [
  ['unity', 'Scripts/CafeKitLoader.cs', 'Resources/cafe_layout.json'],
  ['godot4', 'scripts/cafe_kit_loader.gd', 'cafe_layout.json'],
  ['threejs', 'main.js', 'cafe-layout.json'],
]) {
  test(`${engine} ZIP matches the complete source folder, shared layout and licences`, () => {
    const name = `cozy-cafe-${engine}-starter`;
    const entries = readZipEntries(read(`starters/${name}.zip`));
    const files = new Map(entries.map(({ name, data }) => [name, data]));
    const expected = new Map([['LICENSE', 'LICENSE'], ['LICENSE-ASSETS', 'LICENSE-ASSETS']]);
    const folder = `starters/${engine}/`;
    for (const path of walk(new URL(folder, root))) expected.set(path, folder + path);
    for (const path of [loader, layout, 'README.md']) assert.ok(expected.has(path), path);
    assert.ok(read(expected.get(layout)).equals(read('cafe-layout.json')), 'use the shared room layout');
    assert.equal(files.size, entries.length);
    assert.deepEqual([...files.keys()].sort(), [...expected.keys()].map(path => name + '/' + path).sort());
    for (const [path, source] of expected) {
      const packed = files.get(`${name}/${path}`);
      assert.ok(packed.equals(read(source)), `repack ${source} with node tools/pack-starters.mjs`);
    }
    assert.match(files.get(name + '/LICENSE').toString(), /cozy-cafe-kit/);
  });
}

test('the web starter loads its scripts and modules from the kit', () => {
  const html = read('starters/threejs/index.html').toString();
  for (const match of html.matchAll(/<script\b[^>]*\bsrc=["']([^"']+)["']/gi)) {
    assert.ok(match[1].startsWith('./'), match[1]);
    assert.ok(read('starters/threejs/' + match[1]).length);
  }
  for (const map of html.matchAll(/<script\s+type="importmap"[^>]*>([\s\S]*?)<\/script>/g)) {
    for (const path of Object.values(JSON.parse(map[1]).imports)) {
      assert.ok(path.startsWith('./'), path);
      if (!path.endsWith('/')) assert.ok(read('starters/threejs/' + path).length);
    }
  }
});

test('the room preview runs the same complete layout as the download', () => {
  const html = read('index.html').toString();
  assert.ok(html.includes('./starters/threejs/index.html?embed=1'));
  const layout = JSON.parse(read('cafe-layout.json'));
  const placements = [...layout.placements, ...layout.extra_instances];
  assert.equal(placements.length, 48);
  assert.equal(placements.filter(row => row.id === 'c023').length, 12);
  for (const engine of ['threejs', 'unity', 'godot4']) {
    const path = `shots/starter-${engine}.jpg`;
    assert.ok(html.includes('./' + path));
    assert.ok(read(path).subarray(0, 3).equals(Buffer.from('ffd8ff', 'hex')), path);
  }
});
