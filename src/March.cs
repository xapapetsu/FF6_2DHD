using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
using UCamera = UnityEngine.Camera;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>
    /// The march through the snow at the beginning of the story. The game draws three armours that walk on the spot, slides a flat picture of snow under them, and shows the first names above.
    /// Here they really cross a plain, see target/march_scene.py. How far they are follows the slow slide of the game's own camera, so the march is always exactly as long as the names need.
    /// In maps.txt: "572=Map_40000 | march 8.6". The number says how many units they walk while the game slides its picture by one.
    /// </summary>
    class March
    {
        public const string Eye = "CameraBirdView"; const string Drawing = "VisualInstance"; const float Start = -200f, Slope = .02f, Longest = 3760f, Far = 9000f, Aside = 20000f, Theirs = 5000f, Heavy = 24.7f, Sunk = 1.2f, Stance = 6.2f, Foot = 13f, Behind = 6f; const string LeftLifts = "Default_02", RightLifts = "Default_07";      // Start: where the game's slide begins; Aside: the plain lies far away from everything the game has at these places; Theirs: around here the game has its armours; Heavy: see snow.h; Sunk: how deep the soles sink in
        static readonly Vector2[] Spots = { new Vector2(0f, 0f), new Vector2(27f, 52f), new Vector2(-25f, 98f) };                                                                                  // the armour next to the camera, then those ahead of it
        readonly string[] drawn = new string[3];
        struct Pose { public Transform t; public Vector3 pos, scale; public Quaternion rot; }
        readonly float[] head = new float[7], people = new float[32 * 8]; readonly List<SpriteRenderer> found = new List<SpriteRenderer>(); readonly List<(SpriteRenderer r, Vector3 seen)> walkers = new List<(SpriteRenderer, Vector3)>(); readonly List<Pose> posed = new List<Pose>();
        readonly Task<int> loading; readonly float gait; bool failed, told; int frame = -1; float at, rate, lastGoal, nextSearch; RenderTexture picture; int wasW, wasH, wasDepth;
        int mask; TransparencySortMode sort; Vector3 axis;
        public readonly string Name; public bool Ready { get; private set; } public bool Loading => !Ready && !failed;

        public static bool Is(string[] line) => Gait(line) > 0f;
        static float Gait(string[] line)
        {
            for (int i = 1; line != null && i < line.Length; i++) { var w = line[i].Split((char[])null, StringSplitOptions.RemoveEmptyEntries); if (w.Length == 2 && w[0] == "march" && float.TryParse(w[1], NumberStyles.Float, CultureInfo.InvariantCulture, out float v)) return v; }
            return 0f;
        }

        public March(Fx fx, string file, string[] line) { gait = Gait(line); Name = Path.GetFileNameWithoutExtension(file); loading = Task.Run(() => fx.LoadWorld(file, head)); }
        public void Drop(Fx fx) { Restore(null); Sharpen(0); try { loading.Wait(); } catch { } fx?.DropWorld(); Ready = false; failed = true; }

        /// <summary>True once, when the plain has just been read.</summary>
        public bool Tick()
        {
            if (Ready || failed || !loading.IsCompleted) return false; int n = loading.IsFaulted ? 0 : loading.Result; if (n == 0) { failed = true; Plugin.L.LogError($"the plain {Name} could not be read"); return false; }
            Ready = true; Plugin.L.LogInfo($"March in 3D ready: {Name}, {n} triangles."); return true;
        }

        /// <summary>The game draws this scene in half the size of a modern screen. scale: how many times 320x180 it should be, 0 = as the game had it.</summary>
        public void Sharpen(int scale)
        {
            if (scale <= 0) { if (picture != null) { picture.Release(); picture.width = wasW; picture.height = wasH; picture.depth = wasDepth; picture.Create(); } picture = null; return; }
            if (!Ready || picture != null) return; foreach (var c in UCamera.allCameras) if (c != null && c.name == Eye && c.targetTexture != null) picture = c.targetTexture; if (picture == null) return;
            wasW = picture.width; wasH = picture.height; wasDepth = picture.depth; int w = Math.Max(wasW, 320 * scale); if (w == wasW && wasDepth >= 24) return;
            picture.Release(); picture.width = w; picture.height = w * wasH / wasW; picture.depth = 24; picture.Create(); Plugin.L.LogInfo($"Picture of the march: {wasW}x{wasH} -> {picture.width}x{picture.height}, depth {wasDepth} -> {picture.depth}");
        }

        void Search(UCamera cam)
        {
            if (Time.unscaledTime < nextSearch) return; nextSearch = Time.unscaledTime + .5f; found.Clear();
            foreach (var r in UObject.FindObjectsOfType<SpriteRenderer>()) if (r != null && r.gameObject.layer == 0 && r.gameObject.name.StartsWith(Drawing) && Mathf.Abs(r.transform.position.x - Theirs) < 400f) found.Add(r);
        }

        /// <summary>Before the game's camera draws the march: it gets another place and another view, and the armours stand on the plain. slide: how far the game's own picture has moved.</summary>
        public void Before(UCamera cam, Fx fx, float slide)
        {
            if (!Ready || cam.targetTexture == null || cam.targetTexture.depth == 0) return; Search(cam); walkers.Clear(); posed.Clear();
            foreach (var r in found)
            {
                if (r == null || !r.enabled || r.sprite == null || !r.gameObject.activeInHierarchy || r.sprite.bounds.size.y < 36f) continue;
                walkers.Add((r, cam.WorldToViewportPoint(r.transform.position)));
            }
            walkers.Sort((a, b) => a.seen.y.CompareTo(b.seen.y));                                 // from the front to the back
            if (frame != Time.frameCount)
            {
                float goal = Mathf.Clamp((slide - Start) * gait, 0f, Longest), dt = Mathf.Clamp(Time.unscaledDeltaTime, .001f, .1f); if (frame < 0 || Mathf.Abs(goal - at) > 240f) { at = goal; rate = 0f; } else rate += (Mathf.Clamp((goal - lastGoal) / dt, 0f, 120f) - rate) * (1f - MathF.Exp(-2f * dt));
                at = Mathf.Min(at + dt * Mathf.Max(0f, rate + (goal - at) * .6f), Longest); lastGoal = goal; frame = Time.frameCount;
            }
            float tall = head[6], fov = head[5], pitch = head[4], dist = tall * .5f / Mathf.Tan(fov * .5f * Mathf.Deg2Rad), sway = 9f * MathF.Sin(at * .0016f); var look = new Vector3(sway, at + 7f, at * Slope + tall * .45f);
            var rot = Quaternion.Euler(pitch - 90f, 0f, 0f); var fwd = rot * Vector3.forward; var eye = new Vector3(Aside + look.x, look.y, -look.z) - fwd * dist; int n = 0; var south = Quaternion.Euler(-90f, 0f, 0f); var before = Vector3.zero;
            foreach (var (r, seen) in walkers)
            {
                bool again = n > 0 && (seen - before).sqrMagnitude < 1e-6f; if (!again && n == Spots.Length) break; before = seen; if (!again) n++;      // the game draws head and body one by one, on the same spot
                var s = Spots[n - 1]; var t = r.transform; var b = r.sprite.bounds; float y = at + s.y, z = y * Slope; int k = (n - 1) * 8; var size = b.size; posed.Add(new Pose { t = t, pos = t.localPosition, rot = t.localRotation, scale = t.localScale });
                var now = t.lossyScale; var old = t.localScale; t.localScale = new Vector3(old.x / Mathf.Max(.1f, Mathf.Abs(now.x)), old.y / Mathf.Max(.1f, Mathf.Abs(now.y)), old.z); t.rotation = south; t.position = new Vector3(Aside + s.x, y, -z + b.min.y + Sunk);
                if (!again && drawn[n - 1] != r.sprite.name)                                      // The picture that begins to lift a foot leaves its print. The foot itself still hides it, and it comes to light as the armour walks on.
                {
                    var old1 = drawn[n - 1]; var name = drawn[n - 1] = r.sprite.name; float side = name.StartsWith(LeftLifts) ? -1f : name.StartsWith(RightLifts) ? 1f : 0f; if (old1 != null && side != 0f) fx.Step(s.x + side * Stance, y + Behind, (y + Behind) * Slope, Foot, -side);
                    Steps.Tell?.Invoke($"march,{Time.frameCount},{Time.unscaledTime:F3},{n - 1},{name},{s.x:F1},{y:F2},{side}");
                }
                people[k] = s.x; people[k + 1] = y; people[k + 2] = z; people[k + 3] = 11f; people[k + 4] = size.y; people[k + 5] = 0f; people[k + 6] = size.x * .5f; people[k + 7] = Heavy;
            }
            mask = cam.cullingMask; sort = cam.transparencySortMode; axis = cam.transparencySortAxis; var view = Matrix4x4.Scale(new Vector3(1f, 1f, -1f)) * Matrix4x4.TRS(eye, rot, Vector3.one).inverse;
            cam.worldToCameraMatrix = view; cam.projectionMatrix = Matrix4x4.Perspective(fov, cam.aspect, dist * .2f, Far); cam.transparencySortMode = TransparencySortMode.CustomAxis; cam.transparencySortAxis = fwd; cam.cullingMask = 1;
            var place = Matrix4x4.identity; place.m03 = Aside; place.m22 = -1f; fx.BeginWorld(cam, GL.GetGPUProjectionMatrix(cam.projectionMatrix, true) * view * place, new Vector3(eye.x - Aside, eye.y, -eye.z), dist, people, n);
            if (!told && n > 0) { told = true; Plugin.L.LogInfo($"The march begins at {at:F0}: {n} armours of {walkers.Count} drawings, slide {slide:F1}, " + string.Join(", ", walkers.ConvertAll(w => $"{w.r.sprite.name} at {w.seen.x:F2},{w.seen.y:F2} order {w.r.sortingOrder}"))); }
        }

        public void After(UCamera cam, Fx fx) { if (posed.Count > 0 || cam.cullingMask == 1) fx?.EndWorld(); Restore(cam); }

        void Restore(UCamera cam)
        {
            foreach (var p in posed) if (p.t != null) { p.t.localPosition = p.pos; p.t.localRotation = p.rot; p.t.localScale = p.scale; } posed.Clear();
            if (cam == null || mask == 0) return; cam.ResetWorldToCameraMatrix(); cam.ResetProjectionMatrix(); cam.cullingMask = mask; cam.transparencySortMode = sort; cam.transparencySortAxis = axis; mask = 0;
        }

        /// <summary>For the report.</summary>
        public void Report(System.Text.StringBuilder b)
        {
            b.AppendLine($"march in 3D: {Name}, ready {Ready}, {at:F0} units on the way, {rate:F1} a second, {found.Count} figures, {walkers.Count} drawings, picture {(picture == null ? "none" : picture.width + "x" + picture.height)}");
            foreach (var r in UObject.FindObjectsOfType<SpriteRenderer>())
            {
                if (r == null || r.sprite == null || r.gameObject.layer != 0 || !r.gameObject.activeInHierarchy || Mathf.Abs(r.bounds.center.x - 5000f) > 400f) continue; string path = r.gameObject.name; int n = 0; for (var u = r.transform.parent; u != null && n < 6; u = u.parent, n++) path = u.gameObject.name + "/" + path;
                b.AppendLine($"  figure '{path}' on {r.enabled} picture '{r.sprite.name}' {r.sprite.rect.width:F0}x{r.sprite.rect.height:F0} at {r.transform.position} turned {r.transform.rotation.eulerAngles} scale {r.transform.lossyScale} colour {r.color} order {r.sortingOrder}");
            }
        }
    }
}
