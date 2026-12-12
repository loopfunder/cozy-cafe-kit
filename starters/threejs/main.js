import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const LOCAL_ASSET_BASE = '../../parts';
const LIVE_CDN_BASE = 'https://loopfunder.github.io/cozy-cafe-kit/parts';

const container = document.getElementById('app');
const statusEl = document.getElementById('status');

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x293734);
scene.fog = new THREE.Fog(0x293734, 17, 48);

const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.05, 80);
// Reflected highlights make the copper and brass legible even behind glass.
const room = new RoomEnvironment();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(room, 0.04, 0.1, 60, { size: 64 }).texture;
scene.environmentIntensity = 0.32;
room.dispose?.();
pmrem.dispose();

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
function frameRoom() {
  const distance = Math.max(1.04, 1.18 / camera.aspect);
  controls.target.set(-0.1, 0.731, -0.1);
  camera.position.set(6.05, 4.12, 8.75).multiplyScalar(distance).add(controls.target);
  controls.update();
}
frameRoom();
controls.maxPolarAngle = Math.PI * 0.495;

// Warm cafe lighting rig
const hemi = new THREE.HemisphereLight(0xffead5, 0x6c5341, 1.05);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xffdeb6, 2.35);
sun.position.set(-5.0, 3.15, 1.8);
sun.castShadow = true;
const mapSize = window.innerWidth < 700 ? 1024 : 2048;
sun.shadow.mapSize.set(mapSize, mapSize);
sun.shadow.camera.near = 0.5;
sun.shadow.camera.far = 20;
sun.shadow.camera.left = -6;
sun.shadow.camera.right = 6;
sun.shadow.camera.top = 6;
sun.shadow.camera.bottom = -6;
sun.shadow.bias = -0.0005;
scene.add(sun);

const skyPane = new THREE.MeshBasicMaterial({ color: 0xffdfa6, toneMapped: false });
const barLight = new THREE.PointLight(0xffc98a, 4.5, 6.0, 1.8);
barLight.position.set(0.69, 2.14, 0.20);
scene.add(barLight);

const boothLight = new THREE.PointLight(0xffbc74, 2.25, 5.0, 1.8);
boothLight.position.set(-1.55, 2.05, -0.35);
scene.add(boothLight);

const windowLight = new THREE.PointLight(0xffddb3, 2.45, 5.8, 1.8);
windowLight.position.set(-2.77, 1.92, 0.34);
scene.add(windowLight);

// Shadow receiver under the display plinth.
const apron = new THREE.Mesh(
  new THREE.PlaneGeometry(230, 230),
  new THREE.MeshStandardMaterial({ color: 0x526660, roughness: 0.88 })
);
apron.rotation.x = -Math.PI / 2;
apron.position.y = -0.303;
apron.receiveShadow = true;
scene.add(apron);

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
const prototypeCache = new Map();
const clickable = [];

async function loadPropPrototype(id) {
  if (prototypeCache.has(id)) return prototypeCache.get(id);
  const candidates = [
    `${LOCAL_ASSET_BASE}/${id}/part.glb`,
    `${LOCAL_ASSET_BASE}/${id}/part.gltf`,
    `${LIVE_CDN_BASE}/${id}/part.glb`,
  ];
  for (const url of candidates) {
    try {
      const gltf = await loader.loadAsync(url);
      gltf.scene.traverse((node) => {
        if (node.isMesh) {
          node.castShadow = !node.material.transparent;
          node.receiveShadow = true;
        }
      });
      prototypeCache.set(id, gltf.scene);
      return gltf.scene;
    } catch {
      // Try next fallback URL
    }
  }
  throw new Error(`Could not load prop ${id}`);
}

function placeInstance(proto, entry) {
  const clone = proto.clone(true);
  clone.position.set(entry.position[0], entry.position[1], entry.position[2]);
  clone.rotation.y = THREE.MathUtils.degToRad(entry.rotation_y_deg || 0);
  clone.userData = { id: entry.id, title: entry.title || entry.id };
  scene.add(clone);
  clickable.push(clone);
}

async function boot() {
  const layout = await fetch(new URL('./cafe-layout.json', import.meta.url)).then((r) => r.json());
  addCutaway(layout);
  const titles = new Map(layout.placements.map(({ id, title }) => [id, title]));
  const extras = (layout.extra_instances || []).map((row) => ({ title: titles.get(row.id), ...row }));
  const allEntries = [...layout.placements, ...extras];
  const uniqueIds = [...new Set(allEntries.map((e) => e.id))];
  let loaded = 0;

  await Promise.all(
    uniqueIds.map(async (id) => {
      const proto = await loadPropPrototype(id);
      loaded++;
      statusEl.textContent = `Loaded ${loaded} / ${uniqueIds.length} unique cafe props…`;
      for (const entry of allEntries) {
        if (entry.id === id) placeInstance(proto, entry);
      }
    })
  );
  // The props stay put as the camera moves. Cache the completed shadow map.
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.needsUpdate = true;
  statusEl.textContent = `Ready · ${uniqueIds.length} unique props · ${allEntries.length} placed`;
}

// Click inspector
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
renderer.domElement.addEventListener('pointerdown', (e) => {
  pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(clickable, true);
  if (hits.length) {
    let obj = hits[0].object;
    while (obj && !obj.userData?.id) obj = obj.parent;
    if (obj?.userData?.id) {
      statusEl.textContent = `${obj.userData.id.toUpperCase()} · ${obj.userData.title} · CC0-1.0`;
    }
  }
});

// Camera presets & evening toggle
const setView = (activeBtn, pos, tgt) => {
  if (activeBtn === 'btn-hero') {
    frameRoom();
  } else {
    camera.position.set(...pos);
    controls.target.set(...tgt);
    controls.update();
  }
  document.querySelectorAll('.hud button').forEach((b) => {
    if (b.id !== 'btn-lights') b.classList.toggle('active', b.id === activeBtn);
  });
};
document.getElementById('btn-hero').onclick = () => setView('btn-hero');
document.getElementById('btn-bar').onclick = () => setView('btn-bar', [0.39, 1.63, 2.022], [0.704, 1.07, -0.57]);
document.getElementById('btn-booth').onclick = () => setView('btn-booth', [0.25, 1.42, 1.45], [-1.55, 0.72, -0.45]);

let evening = false;
document.getElementById('btn-lights').onclick = (e) => {
  evening = !evening;
  e.target.classList.toggle('active', evening);
  sun.intensity = evening ? 0.26 : 2.35;
  hemi.intensity = evening ? 0.34 : 1.05;
  barLight.intensity = evening ? 5.3 : 4.5;
  boothLight.intensity = evening ? 3.8 : 2.25;
  windowLight.intensity = evening ? 0.8 : 2.45;
  skyPane.color.setHex(evening ? 0x496080 : 0xffdfa6);
  scene.environmentIntensity = evening ? 0.18 : 0.32;
  scene.background.setHex(evening ? 0x0f0b09 : 0x293734);
  scene.fog.color.copy(scene.background);
};

// Smooth WASD walk controls
const keys = new Set();
window.addEventListener('keydown', (e) => keys.add(e.code));
window.addEventListener('keyup', (e) => keys.delete(e.code));
const forward = new THREE.Vector3();
const right = new THREE.Vector3();
let previous = performance.now();

function animate() {
  requestAnimationFrame(animate);
  const now = performance.now();
  const dt = Math.min((now - previous) / 1000, 0.05);
  previous = now;
  const speed = 2.6 * dt;
  camera.getWorldDirection(forward);
  forward.y = 0;
  forward.normalize();
  right.crossVectors(forward, camera.up).normalize();
  const move = new THREE.Vector3();
  if (keys.has('KeyW')) move.addScaledVector(forward, speed);
  if (keys.has('KeyS')) move.addScaledVector(forward, -speed);
  if (keys.has('KeyD')) move.addScaledVector(right, speed);
  if (keys.has('KeyA')) move.addScaledVector(right, -speed);
  if (move.lengthSq() > 0) {
    camera.position.add(move);
    controls.target.add(move);
  }
  controls.update();
  scene.fog.near = camera.position.distanceTo(controls.target) + 5;
  scene.fog.far = scene.fog.near + 26;
  renderer.render(scene, camera);
}

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  if (document.getElementById('btn-hero').classList.contains('active')) frameRoom();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

boot().catch((err) => { statusEl.textContent = `Load error: ${err.message}`; });
animate();
