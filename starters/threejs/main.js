import * as THREE from './vendor/three.js';
import { shareTextures } from './shared-textures.js';
const { GLTFLoader, OrbitControls, RoomEnvironment } = THREE;

const container = document.getElementById('app');
const statusEl = document.getElementById('status');
const hud = document.querySelector('.hud');
const missing = document.getElementById('missing');
const embedded = new URLSearchParams(location.search).get('embed') === '1';
document.body.classList.toggle('embedded', embedded);
if (matchMedia('(pointer: coarse)').matches) {
  document.getElementById('hint').textContent = 'Drag to orbit · Pinch to zoom · Tap a prop';
}

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.domElement.setAttribute('aria-label', 'Café with movable camera and selectable props');
renderer.domElement.setAttribute('aria-describedby', 'hint');
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x142925);
scene.fog = new THREE.Fog(scene.background, 17, 48);
const camera = new THREE.PerspectiveCamera(42, innerWidth / innerHeight, 0.035, 110);

// One static environment supplies soft highlights in the brass, glass and ceramics.
const room = new RoomEnvironment();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(room, 0.04, 0.1, 60, { size: 64 }).texture;
room.dispose();
pmrem.dispose();

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.1;
controls.minDistance = 0.2;
controls.maxDistance = 65;
controls.maxPolarAngle = Math.PI * 0.49;
controls.zoomSpeed = 0.78;

const sun = new THREE.DirectionalLight(0xffe2bb);
sun.position.set(-5, 5.7, 3.4);
sun.castShadow = true;
const mapSize = innerWidth < 700 ? 1024 : 2048;
sun.shadow.mapSize.set(mapSize, mapSize);
Object.assign(sun.shadow.camera, { near: 0.5, far: 20, left: -6, right: 6, top: 6, bottom: -6 });
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.00013;
sun.shadow.normalBias = 0.002;
sun.shadow.radius = 5;
const hemi = new THREE.HemisphereLight(0xffefda, 0x735a49);
scene.add(hemi, sun);

// A luminous gradient in the existing door and window panes.
const sky = document.createElement('canvas');
sky.width = 4;
sky.height = 128;
const skyMap = new THREE.CanvasTexture(sky);
skyMap.colorSpace = THREE.SRGBColorSpace;
const skyPane = new THREE.MeshBasicMaterial({ map: skyMap, toneMapped: false });
function lamp(x, y, z, color, reach) {
  const light = new THREE.PointLight(color, 1, reach, 1.8);
  light.position.set(x, y, z);
  scene.add(light);
  return light;
}
const barLight = lamp(0.265, 2.06, -0.432, 0xffbe78, 4.5);
const caseLight = lamp(1.433, 2.06, -0.432, 0xffbe78, 4.5);
const boothLight = lamp(-1.47, 2.02, -0.54, 0xffc384, 4.5);
const sconce = lamp(-0.417, 2.01, -2.29, 0xffaf5b, 1.6);
const windowLight = lamp(-2.87, 1.9, 0.15, 0xffe4bc, 5.8);

// Soft contact at the plinth and a seamless backdrop. Computing this once
// per lighting change avoids a post-processing pass and hard shadow cutoffs.
const backdrop = document.createElement('canvas');
backdrop.width = backdrop.height = 512;
const groundMap = new THREE.CanvasTexture(backdrop);
groundMap.colorSpace = THREE.SRGBColorSpace;
groundMap.repeat.setScalar(230 / 22);
groundMap.offset.setScalar((1 - groundMap.repeat.x) / 2);
const apron = new THREE.Mesh(
  new THREE.PlaneGeometry(230, 230),
  new THREE.MeshBasicMaterial({ map: groundMap, toneMapped: false })
);
apron.rotation.x = -Math.PI / 2;
apron.position.y = -0.303;
scene.add(apron);

function paintGround(evening) {
  const ctx = backdrop.getContext('2d');
  const { width } = backdrop;
  const image = ctx.createImageData(width, width);
  const base = evening ? [12, 20, 30] : [20, 41, 37];
  const light = evening ? [30, 36, 41] : [69, 70, 68];
  const edge = evening ? [31, 17, 7] : [92, 67, 38];
  for (let j = 0, offset = 0; j < width; j++) {
    const z = (j / width - 0.5) * 22;
    for (let i = 0; i < width; i++) {
      const x = (i / width - 0.5) * 22;
      const distance = Math.hypot(Math.max(0, Math.abs(x) - 3.755), Math.max(0, Math.abs(z) - 2.855));
      const contact = 1 - 0.47 * Math.exp(-distance / 0.1) - 0.34 * Math.exp(-distance / 0.75);
      const pool = Math.exp(-((x - 0.8) ** 2 + (z - 0.4) ** 2) / 32);
      const glow = Math.exp(-((x + 3.4) ** 2 / 4 + (z - 0.8) ** 2 / 10));
      for (let k = 0; k < 3; k++) {
        image.data[offset++] = (base[k] + light[k] * pool + edge[k] * glow) * contact;
      }
      image.data[offset++] = 255;
    }
  }
  ctx.putImageData(image, 0, 0);
  groundMap.needsUpdate = true;
}

// Give the supplied fittings a supporting wall, notches for the window
// and door, and a presentation base. Keep scenery out of the inspector.
function addCutaway(layout) {
  const pine = new THREE.MeshStandardMaterial({ color: 0x23554b, roughness: 0.66 });
  const oak = new THREE.MeshStandardMaterial({ color: 0x623421, roughness: 0.47 });
  const brass = new THREE.MeshStandardMaterial({ color: 0xd4994c, roughness: 0.33, metalness: 0.80 });
  const batches = new Map();
  const box = (material, x, y, z, w, h, d) => {
    if (!batches.has(material)) batches.set(material, []);
    batches.get(material).push(new THREE.Matrix4().makeScale(w, h, d).setPosition(x, y, z));
  };
  const item = (id) => layout.placements.find((entry) => entry.id === id);
  // An edited starter can still load its remaining pieces without the shell.
  if (!item('c021') || !item('c022')) return;
  const arch = item('c021').position[2];
  const door = item('c022').position[2];
  const side = new THREE.Shape();
  side.moveTo(-2.67, 0).lineTo(-2.67, 3.24).lineTo(2.7, 3.24).lineTo(2.7, 0);
  side.lineTo(door + 0.46, 0).lineTo(door + 0.46, 2.162).lineTo(door - 0.46, 2.162).lineTo(door - 0.46, 0);
  side.lineTo(arch + 0.66, 0).lineTo(arch + 0.66, 1.56);
  side.absarc(arch, 1.56, 0.66, 0, Math.PI, false);
  side.lineTo(arch - 0.66, 0).closePath();
  const wall = new THREE.Mesh(new THREE.ExtrudeGeometry(side, { depth: 0.108, bevelEnabled: false }), pine);
  wall.rotation.y = -Math.PI / 2;
  wall.position.x = -3.511;
  wall.receiveShadow = true;
  wall.castShadow = true;
  scene.add(wall);
  box(skyPane, -3.63, 1.13, arch, 0.012, 2.26, 1.35);
  box(skyPane, -3.63, 1.56, door, 0.012, 1.22, 0.94);
  box(oak, 0, -0.236, 0, 7.51, 0.134, 5.71);
  box(brass, 0, -0.159, 0, 7.457, 0.020, 5.657);
  box(pine, 0, -0.094, 0, 7.45, 0.110, 5.65);
  box(pine, 0, 1.425, -2.725, 7.25, 2.85, 0.110);
  box(oak, 0, 2.81, -2.658, 7.34, 0.12, 0.275);
  box(oak, -3.552, 3.30, -0.025, 0.215, 0.12, 5.56);
  box(oak, -3.410, 2.214, door, 0.20, 0.09, 1.16);
  for (const [x, width] of [[-2.83, 1.30], [3.095, 0.82]]) {
    for (const y of [0.092, 1.04, 2.671]) box(oak, x, y, -2.641, width, 0.076, 0.060);
    for (const sign of [-1, 1]) {
      const offset = x + sign * (width / 2 - 0.022);
      box(oak, offset, 1.36, -2.641, 0.044, 2.72, 0.060);
      box(brass, offset, 1.36, -2.607, 0.008, 2.62, 0.008);
    }
  }
  for (const [z, width] of [[door - 0.85, 0.47], [door + 0.876, 0.62]]) {
    for (const y of [0.145, 0.92, 1.08, 2.19]) box(oak, -3.489, y, z, 0.043, 0.024, width + 0.024);
    for (const sign of [-1, 1]) box(oak, -3.489, 1.17, z + sign * width / 2, 0.043, 2.05, 0.024);
  }
  for (const z of [-2.64, 2.655]) box(oak, -3.53, 1.62, z, 0.206, 3.24, 0.117);
  for (const z of [arch - 1.13, arch, arch + 1.13]) box(oak, -3.459, 2.748, z, 0.114, 0.938, 0.081);
  for (const row of [...layout.placements, ...(layout.extra_instances || [])]) {
    if (row.id !== 'c010' && row.id !== 'c019') continue;
    const [x, , z] = row.position;
    const length = 2.62 + z + 0.096;
    box(oak, x, 2.894, -2.62 + length / 2, 0.104, 0.088, length);
    box(brass, x, 2.894, z + 0.099, 0.11, 0.092, 0.015);
  }
  // Group all the trim by finish so it adds just four draw calls.
  const unit = new THREE.BoxGeometry();
  for (const [material, matrices] of batches) {
    const batch = new THREE.InstancedMesh(unit, material, matrices.length);
    matrices.forEach((matrix, i) => batch.setMatrixAt(i, matrix));
    batch.receiveShadow = batch.castShadow = material !== skyPane;
    scene.add(batch);
  }
}

const loader = new GLTFLoader();
shareTextures(loader);
const prototypeCache = new Map();
const clickable = [];

// Use the full kit layout when launched under starters/threejs. A standalone
// copy can instead keep parts/ beside index.html. No remote fetch on startup.
const placementPath = new URL('.', document.baseURI).pathname;
const localRoots = /\/starters\/threejs\/$/.test(placementPath) ? ['../../parts', './parts'] : ['./parts'];
const publicRoot = 'https://loopfunder.github.io/cozy-cafe-kit/parts';
let preferredFormat = 'glb';
async function loadPropPrototype(id, online) {
  if (prototypeCache.has(id)) return prototypeCache.get(id);
  const formats = preferredFormat === 'glb' ? ['glb', 'gltf'] : ['gltf', 'glb'];
  for (const root of online ? [publicRoot] : localRoots) {
    for (const format of formats) {
      try {
        const gltf = await loader.loadAsync(root + '/' + id + '/part.' + format);
        gltf.scene.traverse((node) => {
          if (!node.isMesh) return;
          node.castShadow = !node.material.transparent;
          node.receiveShadow = true;
        });
        preferredFormat = format;
        prototypeCache.set(id, gltf.scene);
        return gltf.scene;
      } catch {
        // Some checkouts supply only glTF and some downloads supply only GLB.
      }
    }
  }
  throw new Error(id);
}

function placeInstance(proto, entry) {
  const clone = proto.clone(true);
  clone.position.fromArray(entry.position);
  clone.rotation.y = THREE.MathUtils.degToRad(entry.rotation_y_deg || 0);
  clone.userData = { id: entry.id, title: entry.title || entry.id };
  scene.add(clone);
  clickable.push(clone);
}

// Bake soft ambient contact from the actual placement vertices, once.
// Projection in world space keeps the shared tile materials and UVs intact.
function addContacts(receiver, level, ids, surface) {
  const size = 1024;
  const mask = document.createElement('canvas');
  mask.width = mask.height = size;
  const ctx = mask.getContext('2d');
  const point = new THREE.Vector3();
  if (!('filter' in ctx)) return; // Direct shadows still work without canvas filters.
  const radius = level === 0 ? 3 : 1;
  const marks = new Set();
  for (const prop of clickable) {
    if (!ids.includes(prop.userData.id)) continue;
    prop.updateMatrixWorld(true);
    prop.traverse((mesh) => {
      if (!mesh.isMesh) return;
      const positions = mesh.geometry.attributes.position;
      for (let i = 0; i < positions.count; i++) {
        point.fromBufferAttribute(positions, i).applyMatrix4(mesh.matrixWorld);
        if (Math.abs(point.y - level) > 0.04) continue;
        const x = Math.round((point.x / 8 + 0.5) * size);
        const y = Math.round((0.5 - point.z / 8) * size);
        const key = x + size * y;
        if (marks.has(key)) continue;
        marks.add(key);
        ctx.fillRect(x - radius, y - radius, 2 * radius + 1, 2 * radius + 1);
      }
    });
  }
  const paint = document.createElement('canvas');
  paint.width = paint.height = size;
  const brush = paint.getContext('2d');
  brush.fillStyle = 'white';
  brush.fillRect(0, 0, size, size);
  const passes = level === 0 ? [[10, 0.85], [2, 0.62]] : [[4, 0.61], [1.5, 0.54]];
  for (const [blur, strength] of passes) {
    brush.filter = 'blur(' + blur + 'px)';
    brush.globalAlpha = strength;
    brush.drawImage(mask, 0, 0);
  }
  const contact = new THREE.CanvasTexture(paint);
  for (const prop of clickable) {
    if (prop.userData.id !== receiver) continue;
    prop.traverse((mesh) => {
      if (!mesh.isMesh || (surface && !mesh.name.includes(surface))) return;
      mesh.material.onBeforeCompile = (shader) => {
        shader.uniforms.contact = { value: contact };
        shader.vertexShader = 'varying vec2 contactUV;\n' + shader.vertexShader.replace('#include <project_vertex>',
          '#include <project_vertex>\n contactUV = (modelMatrix * vec4(transformed, 1.0)).xz / 8.0 + 0.5;');
        shader.fragmentShader = 'varying vec2 contactUV; uniform sampler2D contact;\n' +
          shader.fragmentShader.replace('#include <opaque_fragment>',
            'outgoingLight *= texture2D(contact, contactUV).r;\n #include <opaque_fragment>');
      };
    });
  }
}

let readyText = '';
async function boot(online = false) {
  missing.hidden = true;
  hud.hidden = false;
  statusEl.textContent = 'Loading the café…';
  const response = await fetch(new URL('./cafe-layout.json', import.meta.url));
  if (!response.ok) throw new Error('Missing cafe-layout.json');
  const layout = await response.json();
  const titles = new Map(layout.placements.map(({ id, title }) => [id, title]));
  const extras = (layout.extra_instances || []).map((row) => ({ title: titles.get(row.id), ...row }));
  const allEntries = [...layout.placements, ...extras];
  const uniqueIds = [...new Set(allEntries.map((e) => e.id))];
  if (!uniqueIds.length || uniqueIds.some((id) => !/^c\d{3}$/.test(id))) throw new Error('Check the layout IDs');
  try {
    // Probe once for the format, so an offline checkout needs just one
    // missing-GLB response to switch the remaining requests to .gltf.
    await loadPropPrototype(uniqueIds[0], online);
    let loaded = 1;
    const pending = await Promise.allSettled(uniqueIds.slice(1).map(async (id) => {
      await loadPropPrototype(id, online);
      statusEl.textContent = 'Loaded ' + (++loaded) + ' of ' + uniqueIds.length + ' café props…';
    }));
    const failed = pending.find((result) => result.status === 'rejected');
    if (failed) throw failed.reason;
  } catch (err) {
    document.getElementById('details').textContent = 'Could not load ' + err.message + ' from ' +
      (online ? 'the public collection.' : 'the local files.');
    notifyHost('cozy-cafe-error');
    missing.hidden = false;
    hud.hidden = true;
    statusEl.textContent = 'Waiting for the model files';
    document.getElementById('btn-retry').focus();
    return;
  }
  addCutaway(layout);
  allEntries.forEach((entry) => placeInstance(prototypeCache.get(entry.id), entry));
  addContacts('c023', 0, ['c004', 'c005', 'c006', 'c007', 'c008', 'c009', 'c017', 'c018', 'c021', 'c022', 'c024', 'c025', 'c029', 'c030']);
  addContacts('c006', 0.7401, ['c012', 'c013', 'c026'], 'marble_top');
  addContacts('c004', 0.944, ['c001', 'c002', 'c003', 'c015', 'c016'], 'counter_marble');
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.needsUpdate = true;
  readyText = 'Ready · ' + uniqueIds.length + ' unique props · ' + allEntries.length + ' placed';
  statusEl.textContent = readyText;
  requestFrame();
  requestAnimationFrame(() => notifyHost('cozy-cafe-ready'));
}
function start(online = false) {
  boot(online).catch((err) => {
    statusEl.textContent = 'Load error: ' + err.message;
    notifyHost('cozy-cafe-error');
  });
}
document.getElementById('btn-retry').onclick = () => start();
document.getElementById('btn-public').onclick = () => start(true);

// Keep the readout and camera controls clear of the plinth. Close-ups use
// a wider vertical field on narrow screens, with the lens on the subject.
let view = 'hero';
function setView(name) {
  controls.enableDamping = false;
  controls.update();
  const top = hud.getBoundingClientRect().bottom;
  const bottom = innerHeight - statusEl.getBoundingClientRect().top;
  const portrait = camera.aspect < 0.88;
  camera.fov = name === 'hero' ? 42 :
    THREE.MathUtils.clamp(THREE.MathUtils.radToDeg(2 * Math.atan(0.253 / camera.aspect)), 42, 65);
  let shift = (bottom - top) / 2;
  if (name === 'hero') {
    const visible = Math.max(innerHeight - top - bottom, innerHeight * 0.4);
    const distance = Math.max(1.04, 1.18 / camera.aspect, 0.87 * innerHeight / visible);
    controls.target.set(-0.1, 0.731, -0.1);
    camera.position.set(6.05, 4.12, 8.75).multiplyScalar(distance).add(controls.target);
    shift += 0.042 * innerHeight / distance;
  } else if (name === 'bar') {
    if (camera.aspect < 0.65) camera.position.set(0.64, 1.7, 2.24);
    else camera.position.set(portrait ? 0.82 : 1.05, 1.7, portrait ? 2.23 : 2.18);
    controls.target.set(portrait ? 0.217 : 0.75, 1.055, -0.54);
  } else {
    camera.position.set(-0.28, 1.47, 1.145);
    controls.target.set(portrait ? -1.57 : -1.72, 0.73, portrait ? -0.17 : -0.25);
  }
  camera.setViewOffset(innerWidth, innerHeight, 0, shift, innerWidth, innerHeight);
  controls.update();
  controls.enableDamping = true;
  view = name;
  updateViewButtons();
  requestFrame();
}
function updateViewButtons() {
  for (const name of ['hero', 'bar', 'booth']) {
    const button = document.getElementById('btn-' + name);
    button.classList.toggle('active', name === view);
    button.setAttribute('aria-pressed', String(view === name));
  }
}
function manualView() {
  if (view) {
    view = null;
    updateViewButtons();
  }
}
for (const name of ['hero', 'bar', 'booth']) {
  document.getElementById('btn-' + name).onclick = () => {
    if (readyText) statusEl.textContent = readyText;
    setView(name);
  };
}

let evening = false;
const lightButton = document.getElementById('btn-lights');
function setLighting(isEvening) {
  evening = isEvening;
  lightButton.classList.toggle('active', evening);
  lightButton.setAttribute('aria-pressed', String(evening));
  sun.intensity = evening ? 0.62 : 3.45;
  sun.color.setHex(evening ? 0x9fbffa : 0xffe2bb);
  hemi.intensity = evening ? 0.43 : 0.8;
  barLight.intensity = caseLight.intensity = evening ? 2.5 : 1.38;
  boothLight.intensity = evening ? 2.1 : 0.85;
  sconce.intensity = evening ? 0.29 : 0.1;
  windowLight.intensity = evening ? 0.95 : 3.6;
  windowLight.color.setHex(evening ? 0x759be8 : 0xffe4bc);
  const ctx = sky.getContext('2d');
  const gradient = ctx.createLinearGradient(0, 0, 0, sky.height);
  gradient.addColorStop(0, evening ? '#20314f' : '#fffced');
  gradient.addColorStop(0.62, evening ? '#536d97' : '#ffe9c4');
  gradient.addColorStop(1, evening ? '#c28e76' : '#dcad80');
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, sky.width, sky.height);
  skyMap.needsUpdate = true;
  scene.environmentIntensity = evening ? 0.13 : 0.23;
  scene.background.setHex(evening ? 0x0c141e : 0x142925);
  scene.fog.color.copy(scene.background);
  paintGround(evening);
  requestFrame();
}
lightButton.onclick = () => setLighting(!evening);

// Inspect taps and clicks, never a pan, pinch or orbit. Include the shell
// in the ray test so a prop behind a closed wall cannot be picked through it.
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
const canvas = renderer.domElement;
let tap = null;
canvas.addEventListener('pointerdown', (e) => {
  tap = e.isPrimary && e.button === 0 ? { id: e.pointerId, x: e.clientX, y: e.clientY } : null;
  if (!tap) manualView();
});
canvas.addEventListener('pointermove', (e) => {
  if (tap && Math.hypot(e.clientX - tap.x, e.clientY - tap.y) > 5) {
    tap = null;
    manualView();
  }
});
canvas.addEventListener('pointercancel', () => { tap = null; });
canvas.addEventListener('wheel', manualView, { passive: true });
canvas.addEventListener('pointerup', (e) => {
  const press = tap;
  tap = null;
  if (!press || e.pointerId !== press.id || !readyText ||
      Math.hypot(e.clientX - press.x, e.clientY - press.y) > 5) return;
  const rect = canvas.getBoundingClientRect();
  pointer.set((e.clientX - rect.left) / rect.width * 2 - 1, 1 - (e.clientY - rect.top) / rect.height * 2);
  raycaster.setFromCamera(pointer, camera);
  let node = raycaster.intersectObjects(scene.children, true)[0]?.object;
  while (node && !node.userData.id) node = node.parent;
  if (!node) { statusEl.textContent = readyText; return; }
  const { id, title } = node.userData;
  statusEl.textContent = id.toUpperCase() + ' · ' + title + (embedded ? '' : ' · CC0-1.0');
  if (/^c(?:00[1-9]|0[12]\d|030)$/.test(id)) notifyHost('cozy-cafe-select', id);
});

function notifyHost(type, id) {
  if (embedded && parent !== window && location.origin !== 'null') {
    parent.postMessage(id ? { type, id } : { type }, location.origin);
  }
}

// Draw as the camera moves, then leave the GPU idle.
let scheduled = false;
function requestFrame() {
  if (!scheduled) {
    scheduled = true;
    requestAnimationFrame(animate);
  }
}
const keys = new Set();
const forward = new THREE.Vector3();
const right = new THREE.Vector3();
const move = new THREE.Vector3();
let previous = performance.now();
window.addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey || !['KeyW', 'KeyA', 'KeyS', 'KeyD'].includes(e.code)) return;
  if (!keys.size) previous = performance.now();
  keys.add(e.code);
  manualView();
  requestFrame();
});
window.addEventListener('keyup', (e) => keys.delete(e.code));
window.addEventListener('blur', () => { keys.clear(); tap = null; });
function animate(now) {
  scheduled = false;
  if (keys.size) {
    const dt = THREE.MathUtils.clamp((now - previous) / 1000, 0, 0.05);
    previous = now;
    camera.getWorldDirection(forward);
    forward.y = 0;
    forward.normalize();
    right.crossVectors(forward, camera.up);
    move.set(0, 0, 0);
    if (keys.has('KeyW')) move.add(forward);
    if (keys.has('KeyS')) move.sub(forward);
    if (keys.has('KeyA')) move.sub(right);
    if (keys.has('KeyD')) move.add(right);
    move.setLength(2.6 * dt);
    camera.position.add(move);
    controls.target.add(move);
    requestFrame();
  }
  controls.update();
  scene.fog.near = camera.position.distanceTo(controls.target) + 5;
  scene.fog.far = scene.fog.near + 26;
  renderer.render(scene, camera);
}
controls.addEventListener('change', requestFrame);

function resize() {
  const ratio = Math.min(2, Math.max(devicePixelRatio, 1.4), Math.sqrt(3200000 / (innerWidth * innerHeight)));
  renderer.setPixelRatio(ratio);
  renderer.setSize(innerWidth, innerHeight);
  camera.clearViewOffset();
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  if (view) setView(view);
  requestFrame();
}
window.addEventListener('resize', resize);
resize();
setLighting(false);
start();
