import test from 'node:test';
import assert from 'node:assert/strict';
import { shareTextures } from '../starters/threejs/shared-textures.js';

test('embedded images share a single in-flight decode and keep independent material settings', async () => {
  let createPlugin, decodes = 0;
  shareTextures({ register(factory) { createPlugin = factory; } });
  function prop(bytes, filter, name = 'brass') {
    return createPlugin({
      json: { images: [{ name, mimeType: 'image/jpeg', bufferView: 0 }], textures: [{ source: 0, sampler: 0 }], samplers: [{ minFilter: filter }] },
      getDependency: async () => new Uint8Array(bytes).buffer,
      loadTexture: async () => {
        const source = ++decodes;
        return { clone: () => ({ source }) };
      },
    }).loadTexture(0);
  }
  const [a, b] = await Promise.all([prop([1, 2], 9729), prop([1, 2], 9729, 'trim')]);
  assert.equal(decodes, 1);
  assert.notEqual(a, b);
  assert.equal(a.source, b.source);
  await prop([1, 3], 9729);
  await prop([1, 2], 9987);
  assert.equal(decodes, 3);
});

test('data URIs deduplicate, failed loads retry and external files use the standard loader', async () => {
  let factory, loads = 0;
  shareTextures({ register(f) { factory = f; } });
  const image = { uri: 'data:image/jpeg;base64,AA==' };
  const plugin = factory({
    json: { images: [image], textures: [{ source: 0 }] },
    loadTexture: async () => ++loads === 1 ? null : { clone: () => ({ ok: true }) },
  });
  assert.equal(await plugin.loadTexture(0), null);
  assert.ok((await plugin.loadTexture(0)).ok);
  assert.ok((await plugin.loadTexture(0)).ok);
  assert.equal(loads, 2);
  image.uri = 'paint.jpg';
  assert.equal(plugin.loadTexture(0), null);
});
