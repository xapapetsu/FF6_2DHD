using System.Collections.Generic;
using UnityEngine;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>Prints pressed into the snow behind anyone who walks. They stay for a while, then the snow fills them in.</summary>
    public class Footprints
    {
        class Walker { public Vector2 last; public float walked; public bool left; public float seen; }
        struct Print { public Vector2 at, dir; public float born; public bool left; }

        const int Max = 600;
        const float Stride = 5.6f, Stance = 1.6f, Width = 2.7f, Length = 4f, FadeTime = 20f, FeetSouth = -0.5f;
        readonly Dictionary<int, Walker> walkers = new Dictionary<int, Walker>();
        readonly List<Print> prints = new List<Print>();
        readonly GameObject go; readonly Mesh mesh; readonly Material mat; readonly Texture2D tex; readonly Terrain land;
        bool dirty; float nextBuild;
        public int Count => prints.Count;

        // One boot sole seen from above, toe at the top. # pressed snow, + softer edge, o lit rim on the side away from the sun.
        static readonly string[] Sole = { "..+##+..", ".+####o.", ".+####o.", ".+####o.", "..+##+o.", "..+##o..", "..+##o..", ".+####o.", ".+####o.", "..+##oo.", "...ooo.." };

        public Footprints(Terrain land, int layer)
        {
            this.land = land; int h = Sole.Length, w = 8;
            tex = new Texture2D(w, h, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave };
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    char k = Sole[h - 1 - y][x];
                    tex.SetPixel(x, y, k == '#' ? new Color(0.24f, 0.33f, 0.53f, 0.88f) : k == '+' ? new Color(0.30f, 0.41f, 0.62f, 0.62f) : k == 'o' ? new Color(0.90f, 0.95f, 1f, 0.75f) : new Color(0, 0, 0, 0));
                }
            tex.Apply(false, false);
            mesh = new Mesh { name = "FF6TwoDHD_Footprints", hideFlags = HideFlags.HideAndDontSave }; mesh.MarkDynamic();
            mat = new Material(Shader.Find("Sprites/Default")) { mainTexture = tex, hideFlags = HideFlags.HideAndDontSave };
            go = new GameObject("FF6TwoDHD_Footprints") { layer = layer, hideFlags = HideFlags.HideAndDontSave };
            go.transform.SetParent(land.Go.transform, false); go.transform.localPosition = new Vector3(0, 0, -0.35f);
            go.AddComponent<MeshFilter>().sharedMesh = mesh; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.sortingOrder = -100;   // under everyone's feet
        }

        /// <summary>Call once per drawn frame for each character, with its position on the map.</summary>
        public void Track(int id, float x, float y)
        {
            var p = new Vector2(x, y); float now = Time.time;
            if (!walkers.TryGetValue(id, out var w) || now - w.seen > 1f) { walkers[id] = new Walker { last = p, seen = now, walked = Stride * 0.5f }; return; }
            w.seen = now; var d = p - w.last; float len = d.magnitude;
            if (len < 0.01f) return;
            w.last = p;
            if (len > 24f) return;                             // moved by the story, not by walking
            w.walked += len; if (w.walked < Stride) return;
            w.walked -= Stride; w.left = !w.left; d /= len;
            var side = new Vector2(-d.y, d.x) * (w.left ? Stance : -Stance); var at = new Vector2(x, y + FeetSouth) + side;
            if (!land.Snow(at.x, at.y)) return;
            if (prints.Count >= Max) prints.RemoveAt(0);
            prints.Add(new Print { at = at, dir = d, born = now, left = w.left }); dirty = true;
        }

        public void Refresh()
        {
            float now = Time.time, life = Mathf.Max(1f, Plugin.PrintSeconds.Value);
            if (!dirty && now < nextBuild) return;
            int gone = 0; while (gone < prints.Count && now - prints[gone].born > life + FadeTime) gone++;
            if (gone > 0) prints.RemoveRange(0, gone);
            dirty = false; nextBuild = now + 0.5f; int n = prints.Count;
            var v = new Vector3[n * 4]; var uv = new Vector2[n * 4]; var c = new Color[n * 4]; var t = new int[n * 6];
            for (int i = 0; i < n; i++)
            {
                var p = prints[i]; var f = p.dir * (Length * 0.5f); var s = new Vector2(p.dir.y, -p.dir.x) * (Width * 0.5f);
                Vector2 a = p.at - s + f, b = p.at + s + f, e = p.at - s - f, g = p.at + s - f; int k = i * 4, q = i * 6;
                v[k] = a; v[k + 1] = b; v[k + 2] = e; v[k + 3] = g;
                uv[k] = new Vector2(0, 1); uv[k + 1] = new Vector2(1, 1); uv[k + 2] = new Vector2(0, 0); uv[k + 3] = new Vector2(1, 0);
                var col = new Color(1, 1, 1, 1f - Mathf.Clamp01((now - p.born - life) / FadeTime)); for (int j = 0; j < 4; j++) c[k + j] = col;
                t[q] = k + 2; t[q + 1] = k; t[q + 2] = k + 1; t[q + 3] = k + 2; t[q + 4] = k + 1; t[q + 5] = k + 3;
            }
            mesh.Clear(); if (n == 0) return;
            mesh.vertices = v; mesh.uv = uv; mesh.colors = c; mesh.triangles = t; mesh.RecalculateBounds();
        }

        public void Dispose() { UObject.Destroy(go); UObject.Destroy(mesh); UObject.Destroy(mat); UObject.Destroy(tex); }
    }
}
