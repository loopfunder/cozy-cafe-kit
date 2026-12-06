import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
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
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1b1511);
scene.fog = new THREE.FogExp2(0x1b1511, 0.042);

const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.05, 80);
camera.position.set(3.85, 2.75, 4.45);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.target.set(-0.35, 0.92, -0.55);
controls.maxPolarAngle = Math.PI * 0.495;

// Warm cafe lighting rig
const hemi = new THREE.HemisphereLight(0xffe7c6, 0x3b2a1e, 0.75);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xffddb0, 2.2);
sun.position.set(-5.0, 4.2, 2.0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 0.5;
sun.shadow.camera.far = 20;
sun.shadow.camera.left = -6;
sun.shadow.camera.right = 6;
sun.shadow.camera.top = 6;
sun.shadow.camera.bottom = -6;
sun.shadow.bias = -0.0005;
scene.add(sun);

const barLight = new THREE.PointLight(0xffb45c, 2.4, 7.0, 1.8);
barLight.position.set(0.65, 2.15, -0.45);
scene.add(barLight);

const boothLight = new THREE.PointLight(0xffaa52, 1.8, 6.0, 1.8);
boothLight.position.set(-1.55, 2.05, -0.35);
scene.add(boothLight);

// Subtle dark wood floor apron beneath the tiled cafe interior
const apron = new THREE.Mesh(
  new THREE.PlaneGeometry(24, 24),
  new THREE.MeshStandardMaterial({ color: 0x1e1712, roughness: 0.88 })
);
apron.rotation.x = -Math.PI / 2;
apron.position.y = -0.003;
apron.receiveShadow = true;
scene.add(apron);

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
          node.castShadow = true;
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
  const layout = await fetch('./cafe-layout.json').then((r) => r.json());
  const allEntries = [...layout.placements, ...(layout.extra_instances || [])];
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
  statusEl.textContent = `Ready · ${uniqueIds.length} unique props (${allEntries.length} placed) · Click any prop`;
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
      statusEl.textContent = `Selected: ${obj.userData.id.toUpperCase()} — ${obj.userData.title} (CC0-1.0)`;
    }
  }
});

// Camera presets & evening toggle
const setView = (pos, tgt, activeBtn) => {
  camera.position.set(...pos);
  controls.target.set(...tgt);
  controls.update();
  document.querySelectorAll('.hud button').forEach((b) => {
    if (b.id !== 'btn-lights') b.classList.toggle('active', b.id === activeBtn);
  });
};
document.getElementById('btn-hero').onclick = () => setView([3.85, 2.75, 4.45], [-0.35, 0.92, -0.55], 'btn-hero');
document.getElementById('btn-bar').onclick = () => setView([0.45, 1.55, 1.45], [0.65, 1.05, -0.65], 'btn-bar');
document.getElementById('btn-booth').onclick = () => setView([0.25, 1.42, 1.45], [-1.55, 0.72, -0.45], 'btn-booth');

let evening = false;
document.getElementById('btn-lights').onclick = (e) => {
  evening = !evening;
  e.target.classList.toggle('active', evening);
  sun.intensity = evening ? 0.35 : 2.2;
  hemi.intensity = evening ? 0.32 : 0.75;
  barLight.intensity = evening ? 5.0 : 2.4;
  boothLight.intensity = evening ? 4.2 : 1.8;
  scene.background.setHex(evening ? 0x0f0b09 : 0x1b1511);
};

// Smooth WASD walk controls
const keys = new Set();
window.addEventListener('keydown', (e) => keys.add(e.code));
window.addEventListener('keyup', (e) => keys.delete(e.code));
const forward = new THREE.Vector3();
const right = new THREE.Vector3();
const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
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
  renderer.render(scene, camera);
}

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

boot().catch((err) => { statusEl.textContent = `Load error: ${err.message}`; });
animate();
