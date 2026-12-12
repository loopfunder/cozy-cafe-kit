using UnityEngine;
using UnityEngine.Rendering.Universal;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Loopfunder.CozyCafeKit
{
    /// <summary>Orbit the assembled cutaway, with WASD panning and scroll to dolly.</summary>
    [RequireComponent(typeof(Camera))]
    public class CafeOrbitCamera : MonoBehaviour
    {
        public Vector3 target = new Vector3(-.1f, .49f, .1f);
        public float distance = 11.86f;
        public float yaw = -34.66f;
        public float pitch = 21.17f;
        public float moveSpeed = 3f;
        [Tooltip("Give narrow screens room for the whole plinth.")]
        public bool fitNarrowScreens = true;
        [Tooltip("Enable URP post-processing and SMAA on this camera.")]
        public bool smoothEdges = true;
        [Range(20f, 80f)] public float fieldOfView = 42f;

        private Camera view;

        private void Awake()
        {
            view = GetComponent<Camera>();
            view.nearClipPlane = .05f;
            if (smoothEdges)
            {
                var options = view.GetUniversalAdditionalCameraData();
                options.renderPostProcessing = true;
                options.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            }
        }

        private void LateUpdate()
        {
            Vector2 turn = Vector2.zero;
            Vector2 pan = Vector2.zero;
            float zoom = 0f;
#if ENABLE_INPUT_SYSTEM
            var mouse = Mouse.current;
            var keyboard = Keyboard.current;
            if (mouse != null)
            {
                if (mouse.leftButton.isPressed || mouse.rightButton.isPressed)
                    turn = mouse.delta.ReadValue() * .18f;
                float wheel = mouse.scroll.ReadValue().y;
                if (wheel != 0f) zoom = Mathf.Sign(wheel) * .35f;
            }
            if (keyboard != null)
            {
                if (keyboard.wKey.isPressed) pan.y++;
                if (keyboard.sKey.isPressed) pan.y--;
                if (keyboard.dKey.isPressed) pan.x++;
                if (keyboard.aKey.isPressed) pan.x--;
            }
#elif ENABLE_LEGACY_INPUT_MANAGER
            if (Input.GetMouseButton(0) || Input.GetMouseButton(1))
                turn = new Vector2(Input.GetAxis("Mouse X"), Input.GetAxis("Mouse Y")) * 3.5f;
            zoom = Input.GetAxis("Mouse ScrollWheel") * 3.5f;
            if (Input.GetKey(KeyCode.W)) pan.y++;
            if (Input.GetKey(KeyCode.S)) pan.y--;
            if (Input.GetKey(KeyCode.D)) pan.x++;
            if (Input.GetKey(KeyCode.A)) pan.x--;
#endif
            yaw += turn.x;
            pitch = Mathf.Clamp(pitch - turn.y, 5f, 82f);
            distance = Mathf.Clamp(distance - zoom, 1.4f, 20f);
            var planar = Quaternion.Euler(0, yaw, 0);
            target += planar * Vector3.ClampMagnitude(new Vector3(pan.x, 0, pan.y), 1f)
                      * (moveSpeed * Time.deltaTime);
            var rotation = Quaternion.Euler(pitch, yaw, 0f);
            float fit = fitNarrowScreens ? Mathf.Max(1f, 1.135f / Mathf.Max(.1f, view.aspect)) : 1f;
            view.fieldOfView = fieldOfView;
            transform.SetPositionAndRotation(target - rotation * Vector3.forward * (distance * fit), rotation);
        }
    }
}
