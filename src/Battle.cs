using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
using Backdrop = Last.Battle.BattleBackgroundController;
using Fighter = Last.Battle.EntityMeshRenderer;
using UCamera = UnityEngine.Camera;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>The camera of a battlefield: low, and looking at the spot where the middle of the fight stands. The place is measured as the fight is, with z up.</summary>
    class Lens
    {
        readonly Vector3 ahead, up; readonly Matrix4x4 view; readonly float fov; public readonly Vector3 Eye; public readonly float Distance;

        /// <summary>head: what the .world file says, see Fx.LoadWorld.</summary>
        public Lens(float[] head)
        {
            float r = head[4] * Mathf.Deg2Rad; fov = head[5]; Distance = head[6] / 2f / Mathf.Tan(fov * Mathf.Deg2Rad / 2f); ahead = new Vector3(0f, Mathf.Cos(r), -Mathf.Sin(r)); up = new Vector3(0f, Mathf.Sin(r), Mathf.Cos(r)); Eye = ahead * -Distance;
            view = Matrix4x4.identity; view.SetRow(1, new Vector4(up.x, up.y, up.z, -Vector3.Dot(up, Eye))); view.SetRow(2, new Vector4(-ahead.x, -ahead.y, -ahead.z, Vector3.Dot(ahead, Eye)));
        }

        /// <summary>A camera that looks nearly level, as on the dunes: it sees the horizon, so the land goes on much further.</summary>
        bool Flat => ahead.z > -.25f;

        /// <summary>part: which part of the painted background the picture shows. Unchanged it is all of it.</summary>
        public Matrix4x4 ToPicture(Matrix4x4 part) => GL.GetGPUProjectionMatrix(part * Matrix4x4.Perspective(fov, 2f, Distance * .2f, Distance * (Flat ? 14f : 4f)), true) * view;

        /// <summary>The spot on the floor that is seen where the fight has x, y.</summary>
        public Vector3 Floor(float x, float y) { var d = ahead * Distance + up * y + new Vector3(x, 0f, 0f); return d.z > -1f ? new Vector3(x, 400f, 0f) : Eye + d * (-Eye.z / d.z); }

        /// <summary>How much larger somebody on that spot has to be than the game draws them, so that the shadow fits. Seen steeply the spots are all about equally far away; a flat camera (the dunes) makes a great difference.</summary>
        public float Larger(Vector3 floor) => !Flat ? 1f : Mathf.Clamp(Vector3.Dot(floor - Eye, ahead) / Distance, .5f, 2f);
    }

    /// <summary>
    /// Fights in 3D places. The game takes a photo of its flat background with a camera of its own and shows that photo behind the fighters. Here the 3D place is drawn into the
    /// photo instead, so what the game does with its background (the waves of a spell, flashes, fading) goes on working, and heroes, enemies and menus stay as they are.
    /// </summary>
    class Battle
    {
        const string PhotoCamera = "CameraBattlebackGround", FightCamera = "CameraBattle"; const int Scale = 5, Nothing = 1 << 31;
        readonly float[] head = new float[7], people = new float[32 * 8]; readonly Dictionary<int, string> names = new Dictionary<int, string>(); readonly List<Fighter> fighters = new List<Fighter>(), flat = new List<Fighter>();
        readonly List<(RenderTexture rt, int w, int h, int depth, FilterMode f)> enlarged = new List<(RenderTexture, int, int, int, FilterMode)>();
        readonly List<Backdrop> drops = new List<Backdrop>(); Task<int> loading; string wanted = "", place = "", shown = ""; bool on, ready, drawing; int cameras; float nextLook, nextSearch, nextCount, asked, wideDrops, wideFighters; readonly List<Transform> tops = new List<Transform>(); UCamera photo, stage; Rect whole; int mask; CameraClearFlags flags; Lens lens; Matrix4x4 toPicture;

        public bool Fighting => photo != null && photo.isActiveAndEnabled;
        public string Status => $"3D place '{place}' ready {ready}, fight on {Fighting}, showing '{Shown()}', {fighters.Count} fighters, larger pictures {enlarged.Count}, found below {string.Join(", ", tops.ConvertAll(t => t == null ? "gone" : t.name))}";

        static string FileFor(string background)
        {
            int i = background.LastIndexOf('_'); if (i < 0 || !background.StartsWith("BG_")) return null;
            var file = Path.Combine(Plugin.TerrainDir.Value, "Battle_" + background.Substring(i + 1) + ".world"); return File.Exists(file) ? file : null;
        }
        static string NameOf(Backdrop d) { var o = d.GetSpriteObj(); var r = o == null ? null : o.GetComponent<SpriteRenderer>(); return r == null || r.sprite == null ? "" : r.sprite.name; }

        /// <summary>The background that the game shows now. It keeps a second, unused one far off to the right.</summary>
        string Shown() { foreach (var d in drops) if (d != null && Mathf.Abs(d.transform.position.x) < 1000f) { var n = NameOf(d); if (n != "") return n; } return ""; }

        /// <summary>
        /// Everything of a kind that is there now. Going through the whole game takes 20 ms, which is a picture that comes late. So that is done at most once a second, only
        /// while nothing is found, and from then on the search stays below the places in the game's tree where something was found before.
        /// </summary>
        List<T> All<T>(float now, ref float wide) where T : Component
        {
            var found = new List<T>(); tops.RemoveAll(t => t == null); foreach (var t in tops) foreach (var x in t.GetComponentsInChildren<T>(false)) if (x != null) found.Add(x);
            if (found.Count > 0 || now < wide) return found;
            wide = now + 1f; foreach (var x in UObject.FindObjectsOfType<T>()) if (x != null) { found.Add(x); var top = x.transform.root; if (!tops.Exists(t => t == top)) tops.Add(top); }
            return found;
        }

        /// <summary>Once a frame, before anything is drawn.</summary>
        public void Tick(Fx fx, bool wantOn)
        {
            on = wantOn && fx != null; float now = Time.unscaledTime;
            if (loading != null && loading.IsCompleted)
            {
                int n = loading.IsFaulted ? 0 : loading.Result; loading = null; ready = n > 0; if (!ready) place = "";
                Plugin.L.LogInfo(ready ? $"Fight in 3D ready: {place}, {n} triangles, after {now - asked:F1} s." : "the 3D place for this fight could not be read"); if (ready) { lens = new Lens(head); toPicture = lens.ToPicture(Matrix4x4.identity); }
            }
            if (on && now >= nextLook)
            {
                nextLook = now + .1f;
                int eyes = UCamera.allCamerasCount;                         // Outside of fights the game's backgrounds stay the same, and a new camera tells when that changes.
                if (drops.Exists(d => d == null) || eyes != cameras || now >= nextSearch && (Fighting || drops.Count == 0)) { cameras = eyes; nextSearch = now + (Fighting ? 1f : 2f); drops.Clear(); long from = Cost.Start(); drops.AddRange(All<Backdrop>(now, ref wideDrops)); Cost.Stop("looking for backgrounds", from); }
                foreach (var d in drops)                                 // the game picks the background while the screen is still fading, which is the time to read ours
                {
                    if (d == null) continue; var n = NameOf(d); int id = d.GetInstanceID(); if (names.TryGetValue(id, out var was) && was == n) continue;
                    names[id] = n; if (n != "" && FileFor(n) != null) wanted = n;
                }
                shown = Shown();
                if (Fighting && (now >= nextCount || fighters.Exists(e => e == null))) { nextCount = now + (fighters.Count == 0 ? .1f : .7f); fighters.Clear(); long from = Cost.Start(); var all = All<Fighter>(now, ref wideFighters); Cost.Stop("looking for fighters", from); foreach (var e in all) if (e.MeshRenderer != null) { if (!e.gameObject.name.Contains("Shadow")) fighters.Add(e); else if (ready && shown == place && e.gameObject.name == "EnemyShadow" && !e.MeshRenderer.forceRenderingOff) { e.MeshRenderer.forceRenderingOff = true; flat.Add(e); } } }      // the game paints an enemy's shadow in the colour of its outline: on a dark floor that is a light stain, and the 3D place has shadows of its own
                if (wanted != "" && wanted != place && loading == null) { var file = FileFor(wanted); ready = false; place = wanted; asked = now; if (file != null) loading = Task.Run(() => fx.LoadWorld(file, head, 1)); }
            }
            if (on && ready && Fighting && shown == place) { Enlarge(); Calm(true); } else { Calm(false); if (enlarged.Count > 0 && (!on || Fighting)) Restore(fx); }
            if (!Fighting && fighters.Count > 0) { fighters.Clear(); Unhide(); }
        }

        /// <summary>
        /// Some of the game's backgrounds sway all the time, every line of the painting a little to the left or right: heat over a desert. That bends bones, grass and shadows
        /// of a 3D place like seaweed, so it stands still there, and the place has hot air of its own, far away. What a spell does to the background is left alone.
        /// </summary>
        void Calm(bool still)
        {
            if (!still && calmed.Count == 0) return;
            if (!still) { foreach (var (r, was) in calmed) if (r != null && r.rasterStatus.amplitude == Vector2.zero) r.rasterStatus = was; calmed.Clear(); return; }
            foreach (var d in drops)
            {
                var own = d == null ? null : d.BackgroundAnimController; var r = d == null ? null : d.RasterAnimation; if (own == null || r == null || !own.isRaster) continue;
                var now = r.rasterStatus; var place = own.rasterStatus; if (now.amplitude == Vector2.zero || now.amplitude != place.amplitude || now.frequency != place.frequency) continue;
                if (!calmed.Exists(c => c.Item1 == r)) { calmed.Add((r, now)); Plugin.L.LogInfo($"The background's own wave stands still: frequency {now.frequency}, amplitude {now.amplitude.x} {now.amplitude.y}, speed {now.speed}."); }
                now.amplitude = Vector2.zero; r.rasterStatus = now;
            }
        }
        readonly List<(Last.Battle.RasterAnimation, Last.Battle.RasterStatus)> calmed = new List<(Last.Battle.RasterAnimation, Last.Battle.RasterStatus)>();

        void Enlarge()
        {
            Larger(photo.targetTexture, 24); var cams = UCamera.allCameras;
            for (int i = 0; i < cams.Length; i++) if (cams[i] != null && cams[i].name == FightCamera && Larger(cams[i].targetTexture, 0)) { Unstage(); stage = cams[i]; whole = stage.rect; Seem(); }
        }
        /// <summary>The game places its pointer hand, the mark over a hero and the damage numbers by the size of this camera's picture. So between two pictures the camera seems to fill only a corner that is as big as the picture used to be.</summary>
        void Seem() { stage.rect = new Rect(whole.x / Scale, whole.y / Scale, whole.width / Scale, whole.height / Scale); }
        void Unstage() { if (stage != null) stage.rect = whole; stage = null; }

        bool Larger(RenderTexture rt, int depth)
        {
            if (rt == null || rt.width > 512) return false; enlarged.RemoveAll(e => e.rt == null || e.rt.GetInstanceID() == rt.GetInstanceID()); enlarged.Add((rt, rt.width, rt.height, rt.depth, rt.filterMode));
            Plugin.L.LogInfo($"Fight picture '{rt.name}': {rt.width}x{rt.height}, depth {rt.depth} -> {rt.width * Scale}x{rt.height * Scale}"); Size(rt, rt.width * Scale, rt.height * Scale, Mathf.Max(depth, rt.depth)); rt.filterMode = FilterMode.Bilinear; return true;
        }
        void Unhide() { foreach (var e in flat) if (e != null && e.MeshRenderer != null) e.MeshRenderer.forceRenderingOff = false; flat.Clear(); }
        void Restore(Fx fx) { fx?.StopWorld(1); Unstage(); Unhide(); foreach (var e in enlarged) if (e.rt != null) { Size(e.rt, e.w, e.h, e.depth); e.rt.filterMode = e.f; } enlarged.Clear(); }
        static void Size(RenderTexture rt, int w, int h, int depth) { rt.Release(); rt.width = w; rt.height = h; rt.depth = depth; rt.Create(); }

        /// <summary>Before a camera draws. True if it is the one that takes the photo.</summary>
        public bool Before(UCamera cam, Fx fx)
        {
            if (stage != null && cam == stage) { cam.rect = whole; return true; }
            if (cam.name != PhotoCamera) return false; photo = cam; var rt = cam.targetTexture; if (!on || !ready || drawing || rt == null || rt.width <= 512 || shown != place) { if (!drawing) fx?.StopWorld(1); return true; }
            int n = 0;
            foreach (var e in fighters)
            {
                if (n == 32) break; var r = e == null ? null : e.MeshRenderer; if (r == null || !r.enabled || !r.gameObject.activeInHierarchy) continue;
                var m = r.sharedMaterial; float there = m != null && m.HasProperty("_Alpha") ? Mathf.Clamp01(m.GetFloat("_Alpha")) : 1f;      // a defeated enemy stays, only invisible
                var b = r.bounds; float wide = b.extents.x * .55f * there; if (wide < 1f || Mathf.Abs(b.center.x) > 220f) continue; var p = lens.Floor(b.center.x, b.min.y); int k = n++ * 8;
                float far = lens.Larger(p); wide *= far; people[k] = p.x; people[k + 1] = p.y; people[k + 2] = .1f; people[k + 3] = wide; people[k + 4] = Mathf.Min(b.size.y * .75f, 60f) * far; people[k + 5] = 0f; people[k + 6] = wide; people[k + 7] = people[k + 4];
            }
            mask = cam.cullingMask; flags = cam.clearFlags; cam.cullingMask = Nothing; cam.clearFlags = CameraClearFlags.SolidColor; drawing = true;      // the flat background stays out of the picture
            fx.BeginWorld(cam, toPicture, lens.Eye, lens.Distance, people, n, 1); return true;
        }

        /// <summary>After a camera has drawn.</summary>
        public void After(UCamera cam, Fx fx) { if (stage != null && cam == stage) Seem(); if (!drawing || cam != photo) return; drawing = false; cam.cullingMask = mask; cam.clearFlags = flags; fx.EndWorld(1); }

        public void Failed(Exception e, Fx fx) { Plugin.L.LogError("fight in 3D: " + e); if (drawing && photo != null) { photo.cullingMask = mask; photo.clearFlags = flags; } drawing = ready = false; try { Restore(fx); } catch { } }
    }
}
