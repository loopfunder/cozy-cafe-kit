// Each downloadable prop is self-contained. In the assembled room many props
// use the same finishes, so share the image decode across GLTFLoader parsers.
export function shareTextures(loader) {
  const cache = new Map();

  async function load(parser, index, texture, image) {
    let source = image.uri;
    if (image.bufferView != null) {
      const bytes = await parser.getDependency('bufferView', image.bufferView);
      const digest = await crypto.subtle.digest('SHA-256', bytes);
      source = Array.from(new Uint8Array(digest)).join('.');
    }
    const sampler = parser.json.samplers?.[texture.sampler];
    const key = JSON.stringify([image.mimeType, source, sampler]);
    let pending = cache.get(key);
    if (!pending) {
      pending = parser.loadTexture(index);
      cache.set(key, pending);
      const forget = () => cache.delete(key);
      pending.then(result => { if (!result) forget(); }, forget);
    }
    // Three shares the underlying Source. Each material keeps its own UV
    // transform and color space, even when it uses the same image bytes.
    const decoded = await pending;
    return decoded ? decoded.clone() : null;
  }

  loader.register(parser => ({
    name: 'CafeSharedTextures',
    loadTexture(index) {
      const texture = parser.json.textures[index];
      const image = parser.json.images?.[texture.source];
      if (!image || texture.extensions) return null;
      if (image.bufferView != null) {
        if (!globalThis.crypto?.subtle) return null;
      } else if (!image.uri?.startsWith('data:image/')) return null;
      return load(parser, index, texture, image);
    },
  }));
}
