// Optional maintenance command. A fresh starter already includes the built module.
import { build } from 'esbuild';
import { readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = dirname(fileURLToPath(import.meta.url));
const root = dirname(dirname(fileURLToPath(import.meta.resolve('three'))));
const licence = await readFile(join(root, 'LICENSE'), 'utf8');
const pkg = JSON.parse(await readFile(join(root, 'package.json'), 'utf8'));
if (pkg.version !== '0.187.0') throw new Error('Expected Three.js r187');
await build({
  entryPoints: [join(dir, 'entry.js')],
  bundle: true, minify: true, target: 'es2020', format: 'esm',
  // Keep embedded GLSL strings intact without raw whitespace in the distributed module.
  supported: { 'template-literal': false }, lineLimit: 1000,
  legalComments: 'none',
  banner: { js: '/*! Three.js r187 and addons\n' + licence.trimEnd() + '\n*/' },
  outfile: join(dir, 'three.js'),
});
await writeFile(join(dir, 'THREE-LICENSE.txt'), licence);
