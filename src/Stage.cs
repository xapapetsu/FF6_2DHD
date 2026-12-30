using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
using UCamera = UnityEngine.Camera;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>
    /// Story scenes that play in front of one painted picture instead of on a map. The game uses the same paintings behind its fights, so the 3D place of the fight stands behind the scene too.
    /// Only the painting is replaced: figures, flashes and texts are still drawn by the game, on top and as sharp as they are in a fight. Whoever flares up in the scene lights the place around, see Flare.
    /// </summary>
    class Stage
    {
        const string MapCamera = "CameraTileMap", PaintingShader = "Unlit/MultipleScrollShader", EffectShader = "Last/FieldEffectEntityShader"; const int ThingLayer = 17, MostFigures = 26; const float HalfWide = 256f, HalfTall = 128f;
        readonly float[] head = new float[7], people = new float[32 * 8]; readonly List<MeshRenderer> painting = new List<MeshRenderer>(); readonly List<Renderer> hidden = new List<Renderer>(); readonly HashSet<(int, int)> spots = new HashSet<(int, int)>();
        class Flame { public Vector2 Feet; public float Up, Goal, Power; } readonly List<Flame> flames = new List<Flame>(); readonly List<(Vector2 feet, float tall)> figures = new List<(Vector2, float)>();
        readonly List<(MeshRenderer board, UCamera cam)> effects = new List<(MeshRenderer, UCamera)>(); readonly List<(ParticleSystem p, ParticleSystemRenderer r)> sparks = new List<(ParticleSystem, ParticleSystemRenderer)>(); float nextSearch;
        readonly Task<int> loading; Lens lens; bool failed; Vector2 told = new Vector2(-9999f, 0f); int crowd = -1;
        public readonly string Name; readonly int higher, glow = 1; public bool Ready { get; private set; }
        public bool Loading => !Ready && !failed;

        /// <summary>In maps.txt a painted scene has the name of a battlefield, such as 581=Battle_19. "| up 34" behind it lets the camera look so many units higher than the painting, to show more of what is far away. "| glow 4" makes whoever flares up four times as bright, for dark ground.</summary>
        public static bool Is(string file) => file != null && file.EndsWith(".world") && Path.GetFileName(file).StartsWith("Battle_");

        public Stage(Fx fx, string file, string[] rules)
        {
            for (int i = 1; rules != null && i < rules.Length; i++) { var w = rules[i].Split((char[])null, StringSplitOptions.RemoveEmptyEntries); if (w.Length == 2 && w[0] == "up" && int.TryParse(w[1], out int more)) higher = more; else if (w.Length == 2 && w[0] == "glow" && int.TryParse(w[1], out int times)) glow = times; else Plugin.L.LogWarning($"maps.txt: '{rules[i].Trim()}' means nothing for a painted scene"); }
            Name = Path.GetFileNameWithoutExtension(file); loading = Task.Run(() => fx.LoadWorld(file, head));
        }
        public void Drop(Fx fx) { Show(); try { loading.Wait(); } catch { } fx?.DropWorld(); Ready = false; failed = true; }

        /// <summary>True once, when the 3D place has just been read.</summary>
        public bool Tick()
        {
            if (Ready || failed || !loading.IsCompleted) return false; int n = loading.IsFaulted ? 0 : loading.Result; if (n == 0) { failed = true; Plugin.L.LogError($"the 3D place {Name} could not be read"); return false; }
            lens = new Lens(head); Ready = true; Plugin.L.LogInfo($"Scene in 3D ready: {Name}, {n} triangles."); return true;
        }

        /// <summary>The parts of the painted picture that a story scene has instead of a map.</summary>
        public static void Find(List<MeshRenderer> into) { into.Clear(); foreach (var r in UObject.FindObjectsOfType<MeshRenderer>()) if (r != null && r.enabled && r.sharedMaterial != null && r.sharedMaterial.shader.name == PaintingShader) into.Add(r); }

        /// <summary>Before the map camera draws: the painting stays out of the picture, and the 3D place is drawn behind everything else, seen as in the fight and moved to where the painting would be.</summary>
        public void Before(UCamera cam, Fx fx, List<(Transform t, bool shadow, Transform root, SpriteRenderer r)> sprites)
        {
            if (cam.name != MapCamera) return; Show(); var rt = cam.targetTexture; if (painting.Count == 0 || painting.Exists(p => p == null)) Find(painting);
            if (!Ready || painting.Count == 0 || rt == null || rt.depth == 0) { fx.StopWorld(); return; }
            var whole = painting[0].bounds; foreach (var p in painting) { whole.Encapsulate(p.bounds); Hide(p); }
            var c = cam.transform.position; float tall = cam.orthographicSize, wide = tall * cam.aspect; var off = new Vector2(c.x - whole.center.x, c.y - whole.center.y + higher);
            if ((off - told).sqrMagnitude > 256f) { told = off; Plugin.L.LogInfo($"The scene shows the painting {whole.size.x:F0}x{whole.size.y:F0} from {off.x:F1},{off.y:F1}."); }
            int n = 0; spots.Clear(); figures.Clear(); foreach (var f in flames) f.Goal = 0f; var middle = new Vector2(whole.center.x, whole.center.y - higher);
            for (int round = 0; round < 2; round++)                      // first the people, then the things. A thing on the very spot of a person is the game's white copy of them, which it fades in and out to let them flash
                foreach (var (t, shadow, root, r) in sprites)
                {
                    if (t == null || r == null || (r.gameObject.layer == ThingLayer) != (round > 0) || !r.enabled || r.sprite == null || !r.gameObject.activeInHierarchy) continue; if (shadow) { Hide(r); continue; }      // the 3D place has shadows of its own
                    var b = r.bounds; float there = r.color.a; if (n == MostFigures || there < .02f || b.size.y < 20f || Mathf.Abs(b.center.x - c.x) > wide + 30f || Mathf.Abs(b.center.y - c.y) > tall + 40f) continue;
                    var spot = ((int)MathF.Round(b.center.x / 4f), (int)MathF.Round(b.min.y / 4f)); var feet = new Vector2(b.center.x, b.min.y) - middle; if (round > 0 && spots.Contains(spot)) { Flare(feet, b.size.y * .45f, there * b.size.y * 420f); continue; }
                    if (there < .3f || !spots.Add(spot)) continue; figures.Add((feet, b.size.y));      // the game draws head and body one by one
                    var p = lens.Floor(feet.x, feet.y); float half = b.extents.x * .55f; int k = n++ * 8;
                    people[k] = p.x; people[k + 1] = p.y; people[k + 2] = .1f; people[k + 3] = half; people[k + 4] = Mathf.Min(b.size.y * .75f, 60f); people[k + 5] = 0f; people[k + 6] = half; people[k + 7] = people[k + 4];
                }
            Sparks(middle);
            if (n != crowd) { crowd = n; Plugin.L.LogInfo($"Figures with a shadow in the scene: {n}."); }
            float keep = MathF.Exp(-14f * Mathf.Min(.1f, Time.unscaledDeltaTime)), now = Time.unscaledTime; flames.RemoveAll(f => f.Goal <= 0f && f.Power < 100f);
            foreach (var f in flames)
            {
                f.Power = f.Goal + (f.Power - f.Goal) * keep; if (n == 32) continue; var p = lens.Floor(f.Feet.x, f.Feet.y); int k = n++ * 8; float flicker = .86f + .08f * MathF.Sin(now * 23f + f.Feet.x) + .06f * MathF.Sin(now * 37f);
                people[k] = p.x; people[k + 1] = p.y - 6f; people[k + 2] = f.Up; people[k + 3] = f.Power * flicker; people[k + 4] = .26f; people[k + 5] = .60f; people[k + 6] = 1f; people[k + 7] = -9f;      // see light() in world.hlsl
            }
            var part = Matrix4x4.identity; part.m00 = HalfWide / wide; part.m11 = HalfTall / tall; part.m03 = -off.x / wide; part.m13 = -off.y / tall;      // the scene shows a part of what the fight's camera sees
            fx.DrawBehind(cam, lens.ToPicture(part), lens.Eye, lens.Distance, people, n);
        }

        /// <summary>Somebody flares up here: their light fills the place. feet: from the middle of the painting; up: how high the light is; power: as the lamps of the 3D places have it.</summary>
        void Flare(Vector2 feet, float up, float power)
        {
            Flame f = null; foreach (var g in flames) if ((g.Feet - feet).sqrMagnitude < 24f * 24f) { f = g; break; }
            if (f == null) flames.Add(f = new Flame()); f.Feet = feet; f.Up = Mathf.Min(up, 32f); f.Goal = Mathf.Max(f.Goal, power * glow);
        }

        /// <summary>Flames and lightning are drawn far away from the scene by a camera of their own, whose picture then hangs in the scene. Where sparks are alive over there, it is bright here.</summary>
        void Sparks(Vector2 middle)
        {
            if (Time.unscaledTime >= nextSearch)
            {
                nextSearch = Time.unscaledTime + .25f; effects.Clear(); sparks.Clear();
                foreach (var r in UObject.FindObjectsOfType<MeshRenderer>())
                    if (r != null && r.enabled && r.sharedMaterial != null && r.sharedMaterial.shader.name == EffectShader && r.sharedMaterial.mainTexture != null) foreach (var q in UCamera.allCameras) if (q != null && q.targetTexture != null && q.targetTexture.GetInstanceID() == r.sharedMaterial.mainTexture.GetInstanceID()) effects.Add((r, q));
                if (effects.Count > 0) foreach (var p in UObject.FindObjectsOfType<ParticleSystem>()) { var r = p.GetComponent<ParticleSystemRenderer>(); if (r != null) sparks.Add((p, r)); }
            }
            if (figures.Count == 0) return;
            foreach (var (board, cam) in effects)
            {
                if (board == null || cam == null || !board.enabled || !board.gameObject.activeInHierarchy) continue; var at = cam.transform.position; var to = board.bounds; float half = cam.orthographicSize;
                foreach (var (p, r) in sparks)
                {
                    if (p == null || r == null || !r.enabled || p.particleCount == 0) continue; var q = r.bounds.center - at; if (Mathf.Abs(q.x) > half || Mathf.Abs(q.y) > half) continue;
                    var spot = new Vector2(to.center.x, to.center.y) + new Vector2(q.x, q.y) * (to.extents.y / half) - middle; var (feet, size) = figures[0]; foreach (var f in figures) if (Mathf.Abs(f.feet.x - spot.x) < Mathf.Abs(feet.x - spot.x)) (feet, size) = f;
                    if (Mathf.Abs(feet.x - spot.x) < size * .5f + 14f) Flare(feet, size * .45f, 14000f + size * 420f); else Flare(new Vector2(spot.x, feet.y), 22f, 16000f);
                }
            }
        }

        /// <summary>For the report: everything the scene shows besides the painting.</summary>
        public void Report(System.Text.StringBuilder b, Vector3 c)
        {
            b.AppendLine($"scene in 3D: {Name}, ready {Ready}, camera {higher} higher, {painting.Count} parts of a painting");
            foreach (var f in flames) b.AppendLine($"  a light of {f.Power:F0} at {f.Feet}, {f.Up:F0} high"); foreach (var (p, r) in sparks) if (p != null && r != null) b.AppendLine($"  sparks '{p.gameObject.name}' alive {p.particleCount} on {r.enabled} middle {r.bounds.center} size {r.bounds.size}");
            foreach (var r in UObject.FindObjectsOfType<Renderer>())
            {
                if (r == null || !r.enabled || r.gameObject.layer == 18) continue; var q = r.bounds; if (Mathf.Abs(q.center.x - c.x) > 180f || Mathf.Abs(q.center.y - c.y) > 110f || q.size.x < 2f) continue; var s = r.TryCast<SpriteRenderer>(); var m = r.sharedMaterial;
                string path = r.gameObject.name; int n = 0; for (var u = r.transform.parent; u != null && n < 5; u = u.parent, n++) path = u.gameObject.name + "/" + path;
                b.AppendLine($"  {r.GetIl2CppType().Name} '{path}' layer {r.gameObject.layer} middle {q.center} size {q.size} shader '{(m == null ? "none" : m.shader.name)}' queue {(m == null ? 0 : m.renderQueue)}" + (s == null ? "" : $" picture '{(s.sprite == null ? "none" : s.sprite.name)}' colour {s.color}"));
            }
        }

        public void After(UCamera cam) { if (cam.name == MapCamera) Show(); }

        void Hide(Renderer r) { if (r.forceRenderingOff) return; r.forceRenderingOff = true; hidden.Add(r); }
        void Show() { foreach (var r in hidden) if (r != null) r.forceRenderingOff = false; hidden.Clear(); }
    }
}
