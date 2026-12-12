import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { sceneBounds } from '../tools/remix/lib.mjs';

const read = (file) => readFileSync(new URL('../' + file, import.meta.url), 'utf8');
const source = read('cafe-layout.json');
const layout = JSON.parse(source);
const rows = [...layout.placements, ...layout.extra_instances];
const first = (id) => rows.find((item) => item.id === id);
const near = (a, b, tolerance = 0.0001) => assert.ok(Math.abs(a - b) <= tolerance,
  'expected ' + a + ' m to be within ' + tolerance + ' m of ' + b + ' m');

// Measure actual vertices with the scene's yaw and translation. A rotated
// local bounding box would overstate the footprint of the round furniture.
function bounds(entry, mesh) {
  const gltf = JSON.parse(read('parts/' + entry.id + '/part.gltf'));
  const scene = gltf.scenes[gltf.scene ?? 0];
  const theta = entry.rotation_y_deg * Math.PI / 360;
  scene.nodes = [gltf.nodes.push({
    translation: entry.position,
    rotation: [0, Math.sin(theta), 0, Math.cos(theta)],
    children: scene.nodes.filter((n) => !mesh || gltf.nodes[n].name === mesh),
  }) - 1];
  return sceneBounds(gltf);
}

const boxes = new Map(rows.map((entry) => [entry, bounds(entry)]));
const box = (id) => boxes.get(first(id));
const separated = (a, b) => assert.ok([0, 1, 2].some((i) =>
  box(a).max[i] < box(b).min[i] || box(b).max[i] < box(a).min[i]),
  a + ' collides with ' + b);

test('the renderer and all three engine starters share one 30-piece layout', () => {
  for (const path of ['threejs/cafe-layout.json', 'godot4/cafe_layout.json', 'unity/Resources/cafe_layout.json']) {
    assert.equal(read('starters/' + path), source, path);
  }
  assert.equal(new Set(layout.placements.map((row) => row.id)).size, 30);
  assert.ok(rows.every((row) => row.position.length === 3 && row.position.every(Number.isFinite)));
});

test('slabs meet edge to edge at floor level underneath every grounded prop', () => {
  const floor = rows.filter((row) => row.id === 'c023');
  const { x, z } = layout.room_bounds;
  const slab = bounds(floor[0], 'c023_floor_tiles_marble');
  near(slab.max[1], 0);
  const { size } = boxes.get(floor[0]);
  near(size[0] * size[2] * floor.length, (x[1] - x[0]) * (z[1] - z[0]));
  const cells = new Set();
  for (const row of floor) {
    const { min, max } = boxes.get(row);
    const column = (min[0] - x[0]) / size[0];
    const line = (min[2] - z[0]) / size[2];
    near(column, Math.round(column));
    near(line, Math.round(line));
    near(row.position[1], floor[0].position[1]);
    assert.ok(min[0] >= x[0] - .001 && max[0] <= x[1] + .001);
    assert.ok(min[2] >= z[0] - .001 && max[2] <= z[1] + .001);
    cells.add([Math.round(column), Math.round(line)].join(','));
  }
  assert.equal(cells.size, floor.length);
  const standing = new Set(['c004', 'c005', 'c006', 'c007', 'c008', 'c009', 'c017',
    'c018', 'c021', 'c022', 'c024', 'c025', 'c029', 'c030']);
  for (const [row, { min, max }] of boxes) {
    if (!standing.has(row.id)) continue;
    near(min[1], slab.max[1]);
    assert.ok(min[0] >= x[0] - .001 && max[0] <= x[1] + .001, row.id);
    assert.ok(min[2] >= z[0] - .001 && max[2] <= z[1] + .001, row.id);
  }
});

test('the espresso chassis clears the raised order ledge and all four feet bear on marble', () => {
  const [x, y, z] = first('c004').position;
  const machine = first('c001');
  const frame = bounds(machine, 'c001_espresso_chassis');
  // c004 has a 260 mm deep pass above the front of the main worktop.
  const back = z - .070;
  const lip = z + .470;
  assert.ok(frame.max[2] < lip && box('c002').max[2] < lip);
  // The 44 mm iron feet are centred 200 mm either side of the origin.
  assert.equal(machine.rotation_y_deg, 0);
  assert.ok(machine.position[2] - .222 >= back && machine.position[2] + .222 < lip);
  for (const id of ['c001', 'c002', 'c003', 'c015', 'c016']) near(box(id).min[1], y + .944);
  for (const id of ['c015', 'c016']) {
    const { min, max } = box(id);
    assert.ok(min[0] >= x + .50 && max[0] <= x + 1.28, id + ' overhangs the inside corner');
    assert.ok(min[2] >= z - .78 && max[2] < z + .73, id);
  }
  const pass = box('c014');
  near(pass.min[1], box('c004').max[1]);
  assert.ok(pass.min[0] >= x - 1.26 && pass.max[0] <= x + .10);
  assert.ok(pass.min[2] >= lip && pass.max[2] <= z + .73);
});

test('the tray, foliage, order carafe and bookshelf have clear silhouettes', () => {
  for (const [a, b] of [
    ['c001', 'c014'], ['c001', 'c002'], ['c002', 'c003'], ['c003', 'c015'],
    ['c015', 'c016'], ['c004', 'c018'], ['c019', 'c020'], ['c022', 'c025'],
  ]) separated(a, b);
  const panels = rows.filter((row) => row.id === 'c024').map((row) => boxes.get(row))
    .sort((a, b) => a.min[0] - b.min[0]);
  assert.ok(panels.every((p) => box('c017').min[2] > p.max[2]));
  for (let i = 1; i < panels.length; i++) near(panels[i].min[0], panels[i - 1].max[0]);
});

test('fixtures meet plaster, canopy and table surfaces', () => {
  const plaster = bounds(first('c024'), 'c024_wall_plaster');
  for (const id of ['c011', 'c027', 'c028']) {
    near(box(id).min[2], plaster.max[2]);
    assert.ok(box(id).min[0] > plaster.min[0] && box(id).max[0] < plaster.max[0]);
  }
  const top = bounds(first('c006'), 'c006_bistro_marble_top');
  for (const id of ['c012', 'c013', 'c026']) near(box(id).min[1], top.max[1]);
  for (const [row, item] of boxes) {
    if (row.id === 'c010' || row.id === 'c019') near(item.max[1], layout.room_bounds.height);
  }
  near(bounds(first('c020'), 'c020_awning_iron').min[1], box('c021').max[1]);
});

test('the live scene fits its frame even at the mobile minimum height', () => {
  // When the flex item has auto width, WebKit can transfer its 360px
  // minimum height through the 4:3 aspect ratio and force a 480px stage.
  const rule = /\.live-stage\s*\{([^}]*)\}/.exec(read('index.html'))?.[1];
  assert.ok(rule, 'Missing live stage styles');
  assert.match(rule, /(?:^|;)\s*(?:width|inline-size)\s*:\s*100%\s*(?:;|$)/);
});
