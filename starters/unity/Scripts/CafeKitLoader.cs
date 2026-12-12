using System;
using System.Collections.Generic;
using UnityEngine;

namespace Loopfunder.CozyCafeKit
{
    /// <summary>
    /// Assembles all 30 CC0-1.0 Cozy Cafe Kit props from Resources/cafe_layout.json
    /// into a cohesive lit Unity URP corner cafe scene with colliders and warm lighting.
    ///
    /// Expects imported .glb/.gltf prefabs under Resources/CozyCafeKit/c001 .. c030
    /// (import via Unity glTFast package: com.unity.cloud.gltfast).
    /// </summary>
    public class CafeKitLoader : MonoBehaviour
    {
        [Header("Layout & Assets")]
        [Tooltip("Resource path (without .json) to cafe_layout.json")]
        public string layoutResourcePath = "cafe_layout";

        [Tooltip("Resources subfolder containing imported c001..c030 prefabs")]
        public string prefabResourceFolder = "CozyCafeKit";

        [Header("Scene Setup")]
        public bool addMeshColliders = true;
        public bool spawnWarmCafeLights = true;
        [Tooltip("Add the storefront, fixture supports and display base from the Three.js starter.")]
        public bool addCutaway = true;

        [Serializable]
        private class PlacementEntry
        {
            public string id;
            public string title;
            public float[] position;
            public float rotation_y_deg;
        }

        [Serializable]
        private class CafeLayoutData
        {
            public PlacementEntry[] placements;
            public PlacementEntry[] extra_instances;
        }

        private readonly Dictionary<string, GameObject> _prefabCache = new Dictionary<string, GameObject>();

        private void Start()
        {
            BuildCafeScene();
        }

        [ContextMenu("Build Cozy Cafe Scene")]
        public void BuildCafeScene()
        {
            // A scene built from the editor menu is already populated at Play.
            const string rootName = "CozyCafeSceneRoot";
            if (transform.Find(rootName) != null) return;

            TextAsset layoutAsset = Resources.Load<TextAsset>(layoutResourcePath);
            if (layoutAsset == null)
            {
                Debug.LogError($"[CozyCafeKit] Missing Resources/{layoutResourcePath}.json");
                return;
            }

            CafeLayoutData layout = JsonUtility.FromJson<CafeLayoutData>(layoutAsset.text);
            if (layout == null || layout.placements == null)
            {
                Debug.LogError("[CozyCafeKit] Failed to parse cafe_layout.json");
                return;
            }

            GameObject root = new GameObject(rootName);
            root.transform.SetParent(transform, false);

            var all = new List<PlacementEntry>(layout.placements);
            if (layout.extra_instances != null) all.AddRange(layout.extra_instances);

            int placed = 0;
            foreach (PlacementEntry entry in all)
            {
                if (string.IsNullOrEmpty(entry.id) || entry.position == null || entry.position.Length < 3)
                    continue;

                GameObject prefab = LoadPropPrefab(entry.id);
                if (prefab == null)
                    continue;

                // glTFast imports geometry with X reflected. Rotate it a half turn
                // to match this layout's reflected Z, then apply the mirrored yaw.
                Vector3 unityPos = new Vector3(entry.position[0], entry.position[1], -entry.position[2]);
                Quaternion unityRot = Quaternion.Euler(0f, 180f - entry.rotation_y_deg, 0f);

                GameObject inst = Instantiate(prefab, unityPos, unityRot, root.transform);
                inst.name = $"{entry.id}_{(string.IsNullOrEmpty(entry.title) ? "Prop" : entry.title)}";

                if (addMeshColliders)
                {
                    foreach (MeshFilter mf in inst.GetComponentsInChildren<MeshFilter>())
                    {
                        if (mf.gameObject.GetComponent<Collider>() == null)
                            mf.gameObject.AddComponent<MeshCollider>();
                    }
                }
                placed++;
            }

            if (addCutaway)
            {
                var window = all.Find(row => row.id == "c021");
                var door = all.Find(row => row.id == "c022");
                if (window != null && door != null)
                {
                    // Keep the supports in the shared layout's right-handed coordinates.
                    var anchors = new List<Vector3>();
                    foreach (var row in all)
                    {
                        if (row.id == "c010" || row.id == "c019")
                            anchors.Add(new Vector3(row.position[0], row.position[1], row.position[2]));
                    }
                    root.AddComponent<CafeCutaway>().Build(window.position[2], door.position[2], anchors.ToArray());
                }
            }

            if (spawnWarmCafeLights)
            {
                CreateWarmPointLight(root.transform, "EspressoBarPendantLight",
                    new Vector3(0.69f, 2.14f, -0.20f), new Color(1f, .835f, .63f), 2.25f, 6f);
                CreateWarmPointLight(root.transform, "BistroBoothLampLight",
                    new Vector3(-1.55f, 2.05f, .35f), new Color(1f, .80f, .58f), 1.45f, 5f);
                CreateWarmPointLight(root.transform, "WindowLight",
                    new Vector3(-2.77f, 1.92f, -.34f), new Color(1f, .895f, .74f), 1.8f, 5.8f);
            }

            Debug.Log($"[CozyCafeKit] Assembled {placed} prop instances across 30 cafe kit assets.");
        }

        private GameObject LoadPropPrefab(string id)
        {
            if (_prefabCache.TryGetValue(id, out GameObject cached))
                return cached;

            string[] paths =
            {
                $"{prefabResourceFolder}/{id}/part",
                $"{prefabResourceFolder}/{id}",
            };

            foreach (string path in paths)
            {
                GameObject loaded = Resources.Load<GameObject>(path);
                if (loaded != null)
                {
                    _prefabCache[id] = loaded;
                    return loaded;
                }
            }

            Debug.LogWarning($"[CozyCafeKit] Prefab not found for {id}. Place imported .glb under Assets/Resources/{prefabResourceFolder}/{id}/part.glb");
            return null;
        }

        private static void CreateWarmPointLight(Transform parent, string lightName, Vector3 pos, Color color, float intensity, float range)
        {
            GameObject go = new GameObject(lightName);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            Light l = go.AddComponent<Light>();
            l.type = LightType.Point;
            l.color = color;
            l.intensity = intensity;
            l.range = range;
            l.shadows = LightShadows.Soft;
        }
    }
}
