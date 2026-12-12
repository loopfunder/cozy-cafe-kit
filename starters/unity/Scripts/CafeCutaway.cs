using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Loopfunder.CozyCafeKit
{
    /// <summary>
    /// Display scenery adapted from this kit's Three.js addCutaway.
    /// All measurements use the layout's metres. Reflect Z once at the mesh boundary.
    /// The original props retain their hierarchy, materials and colliders.
    /// </summary>
    [ExecuteAlways, DisallowMultipleComponent]
    [RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public sealed class CafeCutaway : MonoBehaviour
    {
        [SerializeField, HideInInspector] private bool built;
        [SerializeField, HideInInspector] private float window, door;
        [SerializeField, HideInInspector] private Vector3[] fixtures;

        [System.NonSerialized] private Mesh mesh;
        [System.NonSerialized] private Texture2D contact;
        [System.NonSerialized] private Material[] finishes;
        private const int Pine = 0, Oak = 1, Brass = 2, Glass = 3, Studio = 4;

        public void Build(float windowZ, float doorZ, Vector3[] anchors)
        {
            window = windowZ;
            door = doorZ;
            fixtures = anchors;
            built = true;
            Rebuild();
        }

        private void OnEnable()
        {
            // A scene saved after the editor context-menu build has the measurements.
            // Recreate just the transient geometry after a reload.
            if (built) Rebuild();
        }

        private void OnDisable() => Release();

        private static void Discard(Object item)
        {
            if (!item) return;
            if (Application.isPlaying) Destroy(item);
            else DestroyImmediate(item);
        }

        private void Release()
        {
            if (mesh && TryGetComponent(out MeshFilter filter) && filter.sharedMesh == mesh)
                filter.sharedMesh = null;
            if (finishes != null && finishes.Length > 0 && TryGetComponent(out MeshRenderer renderer) &&
                renderer.sharedMaterial == finishes[0])
                renderer.sharedMaterials = new Material[0];
            Discard(mesh);
            Discard(contact);
            contact = null;
            if (finishes != null)
                foreach (var material in finishes) Discard(material);
            finishes = null;
            mesh = null;
        }

        private static Material Finish(string label, string hex, float gloss, float metal = 0f, bool glow = false)
        {
            // Clone the active pipeline material so the kit does not require a custom shader.
            var pipeline = GraphicsSettings.currentRenderPipeline;
            var template = pipeline ? pipeline.defaultMaterial : null;
            var material = template ? new Material(template) : new Material(Shader.Find("Standard"));
            material.name = label;
            material.hideFlags = HideFlags.HideAndDontSave;
            ColorUtility.TryParseHtmlString(hex, out var tint);
            material.color = tint;
            material.SetFloat("_Metallic", metal);
            material.SetFloat(material.HasProperty("_Smoothness") ? "_Smoothness" : "_Glossiness", gloss);
            if (glow)
            {
                material.EnableKeyword("_EMISSION");
                material.SetColor("_EmissionColor", tint.linear * 1.45f);
                material.SetShaderPassEnabled("ShadowCaster", false);
            }
            return material;
        }

        // The orbit can look across the entire studio. Fade the backdrop gradually
        // and keep a soft contact shadow at the foot of the plinth at any sun angle.
        private static Texture2D StudioMap()
        {
            const int size = 256;
            var map = new Texture2D(size, size, TextureFormat.RGBA32, true, true)
            {
                hideFlags = HideFlags.HideAndDontSave, name = "Studio falloff", wrapMode = TextureWrapMode.Clamp
            };
            var pixels = new Color32[size * size];
            for (int y = 0; y < size; ++y)
            for (int x = 0; x < size; ++x)
            {
                float u = ((x + .5f) / size - .5f) * 24f;
                float v = ((y + .5f) / size - .5f) * 24f;
                float dx = Mathf.Max(0f, Mathf.Abs(u) - 3.755f);
                float dz = Mathf.Max(0f, Mathf.Abs(v) - 2.855f);
                float gap = Mathf.Sqrt(dx * dx + dz * dz);
                float falloff = Mathf.Exp(-.028f * (u * u + v * v));
                float contact = 1f - .64f * Mathf.Exp(-gap * 6f) - .29f * Mathf.Exp(-gap * 1.4f);
                float shade = (.28f + .95f * falloff) * contact;
                pixels[y * size + x] = new Color(shade, shade, shade, 1f);
            }
            map.SetPixels32(pixels);
            map.Apply(true, true);
            return map;
        }

        private void Rebuild()
        {
            Release();
            var geo = new Geometry();
            // The marble floor ends at -39 mm. The base finishes flush with it.
            geo.Sweep();
            geo.Box(Oak, 0, -.236f, 0, 7.51f, .134f, 5.71f, .015f);
            geo.Box(Brass, 0, -.159f, 0, 7.457f, .020f, 5.657f, .004f);
            geo.Box(Pine, 0, -.094f, 0, 7.45f, .110f, 5.65f, .010f);
            foreach (int sign in Geometry.Signs)
            {
                geo.Box(Oak, 0, -.021f, sign * 2.747f, 7.388f, .036f, .094f, .006f);
                geo.Box(Oak, sign * 3.647f, -.021f, 0, .094f, .036f, 5.4f, .006f);
            }

            geo.Box(Pine, 0, 1.425f, -2.725f, 7.25f, 2.85f, .110f);
            geo.Box(Oak, 0, 2.81f, -2.658f, 7.34f, .12f, .275f, .008f);
            geo.Box(Oak, -3.552f, 3.30f, -.025f, .215f, .12f, 5.56f, .008f);
            geo.Box(Brass, 0, 2.8795f, -2.658f, 7.34f, .019f, .285f);
            geo.Box(Brass, -3.552f, 3.3695f, -.025f, .225f, .019f, 5.56f);
            BackPanel(geo, -2.83f, 1.30f);
            BackPanel(geo, 3.095f, .82f);

            Pier(geo, -2.67f, window - .66f);
            Pier(geo, window + .66f, door - .46f);
            Pier(geo, door + .46f, 2.7f);
            geo.Box(Pine, -3.565f, 2.701f, door, .108f, 1.078f, .92f);
            geo.Arch(window);
            geo.Box(Glass, -3.63f, 1.13f, window, .012f, 2.26f, 1.35f);
            geo.Box(Glass, -3.63f, 1.56f, door, .012f, 1.22f, .94f);
            geo.Box(Oak, -3.410f, 2.214f, door, .20f, .09f, 1.16f, .006f);
            geo.Box(Brass, -3.410f, 2.265f, door, .20f, .012f, 1.16f);
            Jamb(geo, door - .85f, .47f);
            Jamb(geo, door + .876f, .62f);
            foreach (float z in new[] { -2.64f, 2.655f })
            {
                geo.Box(Oak, -3.53f, 1.62f, z, .206f, 3.24f, .117f, .008f);
                geo.Box(Brass, -3.421f, 1.62f, z, .012f, 3.19f, .022f);
            }
            foreach (float z in new[] { window - 1.13f, window, window + 1.13f })
                geo.Box(Oak, -3.459f, 2.748f, z, .114f, .938f, .081f, .007f);

            // Two pendant canopies and one hanging planter meet the supports at 2.85 m.
            foreach (var p in fixtures)
            {
                float length = 2.62f + p.z + .096f;
                if (length <= 0f) continue;
                geo.Box(Oak, p.x, 2.894f, -2.62f + length / 2f, .104f, .088f, length, .008f);
                geo.Box(Brass, p.x, 2.894f, p.z + .099f, .11f, .092f, .015f, .002f);
            }

            finishes = new[] {
                Finish("Pine lacquer", "#23554B", .34f),
                Finish("Oak", "#623421", .53f),
                Finish("Brass", "#D4994C", .67f, .80f),
                Finish("Daylight", "#FFDFA6", 0f, 0f, true),
                Finish("Studio green", "#486A67", .06f)
            };
            contact = StudioMap();
            finishes[Studio].mainTexture = contact;
            finishes[Studio].SetShaderPassEnabled("ShadowCaster", false);
            mesh = geo.ToMesh();
            GetComponent<MeshFilter>().sharedMesh = mesh;
            GetComponent<MeshRenderer>().sharedMaterials = finishes;
        }

        private static void BackPanel(Geometry g, float x, float width)
        {
            foreach (float y in new[] { .092f, 1.04f, 2.671f })
                g.Box(Oak, x, y, -2.641f, width, .076f, .060f, .005f);
            foreach (int sign in Geometry.Signs)
            {
                float offset = x + sign * (width / 2f - .022f);
                g.Box(Oak, offset, 1.36f, -2.641f, .044f, 2.72f, .060f, .005f);
                g.Box(Brass, offset, 1.36f, -2.607f, .008f, 2.62f, .008f);
            }
        }

        private static void Pier(Geometry g, float a, float b)
        {
            if (b <= a) return;
            float center = (a + b) / 2f;
            g.Box(Pine, -3.565f, 1.62f, center, .108f, 3.24f, b - a);
            g.Box(Oak, -3.503f, .073f, center, .026f, .146f, b - a);
            g.Box(Brass, -3.498f, .99f, center, .026f, .015f, b - a);
        }

        private static void Jamb(Geometry g, float z, float width)
        {
            foreach (float y in new[] { .145f, .92f, 1.08f, 2.19f })
                g.Box(Oak, -3.489f, y, z, .043f, .024f, width + .024f, .003f);
            foreach (int sign in Geometry.Signs)
                g.Box(Oak, -3.489f, 1.17f, z + sign * width / 2f, .043f, 2.05f, .024f, .003f);
        }

        // Five submeshes keep the turned edges and trim in a single local renderer.
        private sealed class Geometry
        {
            public static readonly int[] Signs = { -1, 1 };
            private static readonly Vector3[] Axes = { Vector3.right, Vector3.up, Vector3.forward };
            private readonly List<Vector3> points = new List<Vector3>();
            private readonly List<int>[] faces = {
                new List<int>(), new List<int>(), new List<int>(), new List<int>(), new List<int>()
            };

            private int studioEnd;

            public Mesh ToMesh()
            {
                var output = new Mesh { name = "Cafe cutaway", hideFlags = HideFlags.HideAndDontSave };
                output.SetVertices(points);
                output.subMeshCount = faces.Length;
                for (int i = 0; i < faces.Length; ++i) output.SetTriangles(faces[i], i);
                output.RecalculateNormals();
                var uv = new Vector2[points.Count];
                var normals = output.normals;
                for (int i = 0; i < studioEnd; ++i)
                {
                    var p = points[i];
                    uv[i] = new Vector2(.5f + p.x / 24f, .5f + p.z / 24f);
                    var radial = new Vector3(p.x, 0, p.z);
                    // Blend the background through the curve, leaving the furniture
                    // and all hard-edged brass and oak faces untouched.
                    normals[i] = radial.magnitude <= 46f ? Vector3.up :
                        (radial.normalized * (46f - radial.magnitude) +
                         Vector3.up * Mathf.Max(0, 23.697f - p.y)).normalized;
                }
                output.normals = normals;
                output.uv = uv;
                output.RecalculateBounds();
                return output;
            }

            private static Vector3 Mirror(Vector3 p) => new Vector3(p.x, p.y, -p.z);

            private void Face(int finish, Vector3 normal, Vector3 a, Vector3 b, Vector3 c, Vector3? d = null)
            {
                int n = points.Count;
                points.Add(Mirror(a)); points.Add(Mirror(b)); points.Add(Mirror(c));
                bool reverse = Vector3.Dot(Vector3.Cross(b - a, c - a), normal) > 0;
                var list = faces[finish];
                list.Add(n); list.Add(n + (reverse ? 2 : 1)); list.Add(n + (reverse ? 1 : 2));
                if (d.HasValue)
                {
                    points.Add(Mirror(d.Value));
                    list.Add(n); list.Add(n + (reverse ? 3 : 2)); list.Add(n + (reverse ? 2 : 3));
                }
            }

            public void Box(int finish, float x, float y, float z, float width, float height, float depth, float edge = 0f)
            {
                var center = new Vector3(x, y, z);
                var radius = new Vector3(width, height, depth) * .5f;
                edge = Mathf.Min(edge, .8f * Mathf.Min(radius.x, Mathf.Min(radius.y, radius.z)));
                var inner = radius - Vector3.one * edge;
                for (int i = 0; i < 3; ++i)
                {
                    int j = (i + 1) % 3, k = (i + 2) % 3;
                    var u = Axes[j] * inner[j];
                    var v = Axes[k] * inner[k];
                    foreach (int sign in Signs)
                    {
                        var normal = Axes[i] * sign;
                        var p = center + normal * radius[i];
                        Face(finish, normal, p-u-v, p+u-v, p+u+v, p-u+v);
                        if (edge == 0f) continue;
                        foreach (int other in Signs)
                        {
                            var m = center + sign * u + other * v;
                            var a = m + Axes[j] * (sign * edge);
                            var b = m + Axes[k] * (other * edge);
                            var t = Axes[i] * inner[i];
                            Face(finish, sign * Axes[j] + other * Axes[k], a-t, a+t, b+t, b-t);
                        }
                    }
                }
                if (edge == 0f) return;
                foreach (int sx in Signs)
                foreach (int sy in Signs)
                foreach (int sz in Signs)
                {
                    var normal = new Vector3(sx, sy, sz);
                    var p = center + Vector3.Scale(inner, normal);
                    Face(finish, normal, p + Vector3.right * (sx * edge),
                        p + Vector3.up * (sy * edge), p + Vector3.forward * (sz * edge));
                }
            }

            public void Sweep()
            {
                // A curved studio floor keeps the skybox seam out of tall and wide views.
                const int sectors = 64, steps = 12;
                Vector3 Ray(int i) => new Vector3(Mathf.Cos(i * 2f * Mathf.PI / sectors),
                    0, Mathf.Sin(i * 2f * Mathf.PI / sectors));
                Vector3 Point(Vector3 ray, int step)
                {
                    float t = Mathf.Min(steps, step) * .5f * Mathf.PI / steps;
                    float height = step > steps ? 60f : 23.697f - 24f * Mathf.Cos(t);
                    return ray * (46f + 24f * Mathf.Sin(t)) + Vector3.up * height;
                }
                for (int i = 0; i < sectors; ++i)
                {
                    var a = Ray(i);
                    var b = Ray(i + 1);
                    Face(Studio, Vector3.up, Vector3.down * .303f, Point(a, 0), Point(b, 0));
                    for (int j = 0; j <= steps; ++j)
                        Face(Studio, Vector3.up - a, Point(a, j), Point(a, j+1), Point(b, j+1), Point(b, j));
                }
                studioEnd = points.Count;
            }

            public void Arch(float z)
            {
                // Join the two sides and soffit of the fanlight with 48 arc segments.
                Vector3 Arc(int i) => new Vector3(-3.511f,
                    1.56f + .66f * Mathf.Sin(i * Mathf.PI / 48f),
                    z + .66f * Mathf.Cos(i * Mathf.PI / 48f));
                var thickness = Vector3.left * .108f;
                for (int i = 0; i < 48; ++i)
                {
                    var a = Arc(i);
                    var b = Arc(i + 1);
                    var c = new Vector3(b.x, 3.24f, b.z);
                    var d = new Vector3(a.x, 3.24f, a.z);
                    Face(Pine, Vector3.right, a, b, c, d);
                    Face(Pine, Vector3.left, a+thickness, b+thickness, c+thickness, d+thickness);
                    Face(Pine, Vector3.down, a, a+thickness, b+thickness, b);
                    Face(Pine, Vector3.up, d, d+thickness, c+thickness, c);
                }
            }
        }
    }
}
