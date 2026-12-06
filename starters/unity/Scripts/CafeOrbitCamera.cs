using UnityEngine;

namespace Loopfunder.CozyCafeKit
{
    /// <summary>
    /// Simple Orbit + WASD camera controller for exploring the Cozy Cafe Kit scene in Unity.
    /// </summary>
    public class CafeOrbitCamera : MonoBehaviour
    {
        public Vector3 target = new Vector3(-0.35f, 0.92f, 0.55f);
        public float distance = 5.9f;
        public float yaw = -38f;
        public float pitch = 24f;
        public float moveSpeed = 3.0f;

        private void LateUpdate()
        {
            if (Input.GetMouseButton(0) || Input.GetMouseButton(1))
            {
                yaw += Input.GetAxis("Mouse X") * 3.5f;
                pitch = Mathf.Clamp(pitch - Input.GetAxis("Mouse Y") * 3.0f, 5f, 82f);
            }

            float scroll = Input.GetAxis("Mouse ScrollWheel");
            distance = Mathf.Clamp(distance - scroll * 3.5f, 1.4f, 14f);

            Quaternion rot = Quaternion.Euler(pitch, yaw, 0f);
            Vector3 fwd = rot * Vector3.forward;
            fwd.y = 0f;
            fwd.Normalize();
            Vector3 right = Vector3.Cross(Vector3.up, fwd).normalized;

            float dt = Time.deltaTime;
            if (Input.GetKey(KeyCode.W)) target += fwd * (moveSpeed * dt);
            if (Input.GetKey(KeyCode.S)) target -= fwd * (moveSpeed * dt);
            if (Input.GetKey(KeyCode.D)) target += right * (moveSpeed * dt);
            if (Input.GetKey(KeyCode.A)) target -= right * (moveSpeed * dt);

            transform.position = target - rot * (Vector3.forward * distance);
            transform.LookAt(target);
        }
    }
}
