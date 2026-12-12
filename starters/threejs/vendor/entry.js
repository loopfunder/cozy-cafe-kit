// Explicit exports keep the offline runtime limited to the modules used by main.js.
export {
  ACESFilmicToneMapping, BoxGeometry, CanvasTexture, Color, DirectionalLight,
  ExtrudeGeometry, Fog, HemisphereLight, InstancedMesh, MathUtils, Matrix4,
  Mesh, MeshBasicMaterial, MeshStandardMaterial, PCFShadowMap, PMREMGenerator,
  PerspectiveCamera, PlaneGeometry, PointLight, Raycaster, SRGBColorSpace,
  Scene, Shape, Vector2, Vector3, WebGLRenderer
} from 'three';
export { OrbitControls } from 'three/addons/controls/OrbitControls.js';
export { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
