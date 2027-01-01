using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using Last.Entity.Field;
using Last.Interpreter;
using UnityEngine;

namespace FF6TwoDHD
{
    /// <summary>
    /// Figaro Castle in the desert: a building in sections that drives, sinks and burns. The table is written by target/castle_write.py; places are pixels of the original map, heights are above the sand.
    /// "gone 1:24 !1:138": as long as the first mark of the story is set and the second is not, there is only sand.
    /// "drive 2 16 64": the numbers of the game's own drawings of the west and the east tower, and how far each drives until it touches the core. The 3D wings have no clock of their own: they stand where the game has moved its drawings.
    /// "door x y z reach west|east": a small door that rides along with a wing. "sink 262": how far everything goes down. It starts when the game's scene scrolls its flat castle away. In 3D that takes longer, so the scene waits for it.
    /// "look x y z pitch tall": where the camera goes for that. "hide 2 3 4 ...": the numbers of the drawings that have become 3D; "player" among them: nobody is to be seen where the game leaves the player. "wall x y x y z [z]": a block of the castle and how high it is, to know who is hidden; a bridge also says where its underside is. "leap 577 x y z x y near": who has this number jumps from the first place, so high up, to the second. "fire x y, x y z, half width": a fire of the game at the first place burns at the second.
    /// </summary>
    sealed class Castle
    {
        const int Core = 1, West = 2, East = 3, Posts = 4, LeftLeaf = 5, RightLeaf = 6, SmallDoor = 7, State = 99, Slot = 15; const string Scroll = "レイヤースクロール：フィガロ城"; const double Hold = 6.9;      // Hold: how long the scene waits until it fades out
        readonly List<(Vector3 low, Vector3 high)> walls = new List<(Vector3, Vector3)>(); float cover; bool alone; int hero;
        sealed class Leap { public Vector2 From, To; public float Up, Near; }
        readonly Dictionary<int, Leap> leaps = new Dictionary<int, Leap>(); readonly Dictionary<int, Leap> leapers = new Dictionary<int, Leap>(); Heights bare;
        sealed class Fire { public Vector2 At; public Vector3 To; public float Half; public Transform Drawn; }
        readonly List<string> gone = new List<string>(); readonly HashSet<int> hidden = new HashSet<int>(), roots = new HashSet<int>(); readonly List<(Vector3 at, float reach, bool east)> doors = new List<(Vector3, float, bool)>(); readonly List<Fire> fires = new List<Fire>();
        int west = -1, east = -1, met = -1; float way, depth, next, began = -1f, sunk, asked; bool away; Transform westT, eastT; float westX, eastX, westGo, eastGo, westRoll, eastRoll; Vector3 look; float pitch, tall; bool looks;
        readonly float[] moves = new float[16 * 12]; IntPtr script; int scroll = -1; double own; readonly CultureInfo c = CultureInfo.InvariantCulture;

        /// <summary>Null for all other places.</summary>
        public static Castle Load(string file)
        {
            if (!File.Exists(file)) return null; var s = new Castle(); float N(string t) => float.Parse(t, s.c);
            foreach (var line in File.ReadAllLines(file))
            {
                var a = line.Split('#')[0].Split(' ', StringSplitOptions.RemoveEmptyEntries); if (a.Length == 0) continue;
                if (a[0] == "gone") for (int i = 1; i < a.Length; i++) s.gone.Add(a[i]);
                else if (a[0] == "hide") for (int i = 1; i < a.Length; i++) if (a[i] == "player") s.alone = true; else s.hidden.Add(int.Parse(a[i], s.c));
                else if (a[0] == "drive" && a.Length == 4) { s.west = int.Parse(a[1], s.c); s.east = int.Parse(a[2], s.c); s.way = s.westGo = s.eastGo = N(a[3]); }
                else if (a[0] == "door" && a.Length == 6) s.doors.Add((new Vector3(N(a[1]), N(a[2]), N(a[3])), N(a[4]), a[5] == "east"));
                else if (a[0] == "sink" && a.Length == 2) s.depth = N(a[1]);
                else if (a[0] == "look" && a.Length == 6) { s.look = new Vector3(N(a[1]), N(a[2]), N(a[3])); s.pitch = N(a[4]); s.tall = N(a[5]); s.looks = true; }
                else if (a[0] == "leap" && a.Length == 8) s.leaps[int.Parse(a[1], s.c)] = new Leap { From = new Vector2(N(a[2]), N(a[3])), Up = N(a[4]), To = new Vector2(N(a[5]), N(a[6])), Near = N(a[7]) };
                else if (a[0] == "wall" && (a.Length == 6 || a.Length == 7)) s.walls.Add((new Vector3(N(a[1]), N(a[2]), a.Length == 7 ? N(a[6]) : 0f), new Vector3(N(a[3]), N(a[4]), N(a[5]))));
                else if (a[0] == "fire" && a.Length == 7) s.fires.Add(new Fire { At = new Vector2(N(a[1]), N(a[2])), To = new Vector3(N(a[3]), N(a[4]), N(a[5])), Half = N(a[6]) });
                else throw new InvalidDataException(file + ": " + line);
            }
            s.bare = Heights.Load(file.Substring(0, file.Length - 7) + "_bare.heights"); s.fires.Sort((p, q) => p.To.y.CompareTo(q.To.y)); if (s.fires.Count > 16 || s.doors.Count > 2) throw new InvalidDataException(file + ": at most 16 fires and 2 doors"); return s;      // what is behind is drawn first
        }

        /// <summary>The game numbers everything on a map. Finds what has become 3D by these numbers, and its fires by where they burn. place: where something is on the original map.</summary>
        void Meet(Func<Vector3, Vector2> place)
        {
            var list = Last.Management.EntityManager.Instance?.registerEntityList; int n = list == null ? 0 : list.Count; float now = Time.unscaledTime; if (n == met && now < next) return; met = n; next = now + 1f; roots.Clear(); leapers.Clear(); foreach (var f in fires) f.Drawn = null;
            for (int i = 0; i < n; i++)
            {
                var e = list[i]?.TryCast<FieldEntity>(); var p = e == null ? null : e.Property; if (p == null) continue; int id = p.EntityId; var t = e.transform;
                if (leaps.TryGetValue(id, out var leap)) leapers[t.GetInstanceID()] = leap; if (hidden.Contains(id)) roots.Add(t.GetInstanceID()); if (id == west && westT == null) { westT = t; westX = t.position.x; } if (id == east && eastT == null) { eastT = t; eastX = t.position.x; }
                if (fires.Count == 0 || p.Name == null || !p.Name.Contains('炎')) continue; var at = place(t.position); foreach (var f in fires) if (Mathf.Abs(f.At.x - at.x) + Mathf.Abs(f.At.y - at.y) < 12f) { f.Drawn = t; roots.Add(t.GetInstanceID()); break; }
            }
        }

        /// <summary>Is this drawing one that stands there in 3D?</summary>
        public bool Is(Transform root) { if (root == null) return false; int id = root.GetInstanceID(); return id == hero || roots.Contains(id); }

        /// <summary>The figure of the player. While the castle dives it waits on the sand where the west tower stood, although everybody has ridden away.</summary>
        public void Hero(Transform player) { hero = alone && player != null ? player.GetInstanceID() : 0; }

        /// <summary>Does this glow belong to something that has become 3D? The game gives every fire one besides its drawing, and it would stay in the air when the castle goes down.</summary>
        public bool Owns(Transform t) { for (int n = 0; t != null && n < 12; t = t.parent, n++) if (Is(t)) return true; return false; }

        /// <summary>
        /// Somebody whom the camera follows can pass behind a wall. Then the wall has to be sharp, not the hidden place behind it. Both on the 3D map: x, y to the south, height.
        /// Says how far from the person to the camera the wall lies that one sees, 0 to 1, and glides there and back.
        /// </summary>
        public float Covered(Vector3 who, Vector3 eye)
        {
            float far = 0f; if (!away) foreach (var (low, high) in walls)
            {
                float t0 = 0.002f, t1 = 1f;
                Between(who.x, eye.x, low.x, high.x, ref t0, ref t1); Between(who.y, eye.y, low.y, high.y, ref t0, ref t1); Between(who.z, eye.z, low.z, high.z, ref t0, ref t1); if (t0 < t1) far = Mathf.Max(far, t1);
            }
            cover = Mathf.Lerp(cover, far, 1f - MathF.Exp(-5f * Mathf.Min(Time.unscaledDeltaTime, 0.1f))); return cover < 0.002f ? 0f : cover;
        }

        static void Between(float from, float to, float low, float high, ref float t0, ref float t1)
        {
            float d = to - from; if (Mathf.Abs(d) < 0.001f) { if (from < low || from > high) t1 = -1f; return; }
            float a = (low - from) / d, b = (high - from) / d; t0 = Mathf.Max(t0, Mathf.Min(a, b)); t1 = Mathf.Min(t1, Mathf.Max(a, b));
        }

        /// <summary>How high people stand once the castle is gone. Null while it is there.</summary>
        public Heights Bare => away ? bare : null;

        /// <summary>Is this somebody who jumps off a wall in a scene, and are they on their way, or on the edge? The game knows no heights, so it only slides them across. t: how far they have come, 0 to 1.</summary>
        public bool Leaps(Transform root, float x, float y, out float up, out Vector2 from, out Vector2 to, out float t)
        {
            up = t = 0f; from = to = default; if (root == null || leapers.Count == 0 || !leapers.TryGetValue(root.GetInstanceID(), out var k)) return false;
            var p = new Vector2(x, y) - k.From; var d = k.To - k.From; float along = Vector2.Dot(p, d) / d.sqrMagnitude, aside = (p - d * along).magnitude; up = k.Up; from = k.From; to = k.To; t = Mathf.Clamp01(along);
            return along >= 1f ? false : along > 0f && aside < 14f || p.magnitude < k.Near;
        }

        /// <summary>Follows the game's scene. shown: the 3D castle is what one sees; otherwise the scene has to keep its own time.</summary>
        public void Follow(bool shown, Func<Vector3, Vector2> place)
        {
            float now = Time.unscaledTime, step = Mathf.Min(Time.unscaledDeltaTime, 0.05f); if (shown) Meet(place); if (gone.Count > 0 && now >= asked) { asked = now + 0.5f; away = true; foreach (var m in gone) away &= m[0] == '!' ? !Story.Has(m.Substring(1)) : Story.Has(m); }
            if (depth > 0f) Listen(shown, now); if (!shown || west < 0) return;
            void Drive(Transform t, float from, float sign, ref float go, ref float roll) { float was = go; if (t != null) go = Mathf.Min(go, way - Mathf.Clamp((t.position.x - from) * sign, 0f, way)); roll = Mathf.MoveTowards(roll, was - go > 0.01f ? 1f : 0f, step / (was - go > 0.01f ? 0.4f : 0.9f)); }      // the dust settles slower than it rises
            Drive(westT, westX, 1f, ref westGo, ref westRoll); Drive(eastT, eastX, -1f, ref eastGo, ref eastRoll);
        }

        /// <summary>The scene scrolls the flat castle down, waits 2.3 seconds and fades out. That is where ours begins to sink, and it needs a little longer.</summary>
        void Listen(bool shown, float now)
        {
            var cores = Integrator.Instance?.cores; var core = cores == null || cores.Length <= Integrator.kMainCoreID ? null : cores[Integrator.kMainCoreID]; var m = core?.mnemonics; if (m == null) return;
            if (m.Pointer != script) { script = m.Pointer; scroll = -1; for (int i = 0; i + 1 < m.Length; i++) if (m[i] != null && m[i].mnemonic == "SysCall" && m[i].operands?.sValues != null && m[i].operands.sValues.Length > 0 && m[i].operands.sValues[0] == Scroll && m[i + 1].mnemonic == "Wait") { scroll = i; own = 0; break; } }
            if (scroll < 0) return; var wait = m[scroll + 1].operands.rValues; int at = core.programCounter.currentAddress;
            if (at <= scroll) { if (own == 0) { own = wait[0]; if (own >= Hold) own = 2.3; } double want = shown ? Hold : own; if (wait[0] != want) wait[0] = want; } else if (began < 0f && at < scroll + 6) began = now;
        }
        /// <summary>Gives the scene its own time back.</summary>
        public void Leave() { try { if (scroll >= 0 && own > 0) { var m = Integrator.Instance.cores[Integrator.kMainCoreID].mnemonics; if (m != null && m.Pointer == script) m[scroll + 1].operands.rValues[0] = own; } } catch (Exception e) { Plugin.L.LogWarning("the scene keeps its longer pause: " + e.Message); } }

        static float Soft(float t) { t = Mathf.Clamp01(t); return t * t * (3f - 2f * t); }
        float Since => began < 0f ? -1f : Time.unscaledTime - began;
        /// <summary>How far the camera has gone from where the game has it to the place from which one sees everything go down (0 to 1), and that place.</summary>
        public float Away(out Vector3 to, out float pitch, out float tall) { to = look; pitch = this.pitch; tall = this.tall; return looks ? Soft(Since / 2.6f) : 0f; }

        /// <summary>Where the sections are now. toFile: from a place on the original map to the 3D map's own numbers.</summary>
        public void Hand(Fx fx, Func<Vector2, Vector2> toFile)
        {
            if (gone.Count == 0 && west < 0) return; float s = Since; sunk = s < 0f ? 0f : depth * Mathf.Pow(Mathf.Clamp01((s - 0.8f) / 5.3f), 1.3f); Array.Clear(moves, 0, moves.Length);
            float stir = s < 0f ? 0f : Soft((s - 0.4f) / 1f) * (1f - Soft((s - 6f) / 1.1f)), pit = s < 0f ? 0f : 17f * Soft((s - 1.2f) / 2.5f) * (1f - Soft((s - 5.7f) / 1.3f)); int n = 0;
            void Put(float part, Vector3 at, float slide, float down) { int o = n++ * 12; moves[o] = at.x; moves[o + 1] = at.y; moves[o + 2] = at.z; moves[o + 3] = part; moves[o + 6] = 1f; moves[o + 8] = slide; moves[o + 10] = -down; }
            if (west >= 0)
            {
                Put(Core, default, 0f, sunk); Put(West, default, way - westGo, sunk); Put(East, default, eastGo - way, sunk); Put(Posts, default, 0f, Mathf.Min(sunk * 0.9f, 80f)); Put(LeftLeaf, default, 0f, sunk); Put(RightLeaf, default, 0f, sunk);
                foreach (var (at, reach, e) in doors) { var q = toFile(new Vector2(at.x, at.y)); Put(SmallDoor + reach * 0.001f, new Vector3(q.x, q.y, at.z), e ? eastGo - way : way - westGo, sunk); } Put(SmallDoor, default, 0f, sunk);
            }
            int k = Slot * 12; moves[k] = away ? 9999f : sunk; moves[k + 1] = away ? way : west < 0 ? 64f : westGo; moves[k + 2] = pit; moves[k + 3] = State; moves[k + 4] = stir; moves[k + 5] = westRoll; moves[k + 6] = away ? 1f : 0f; moves[k + 8] = away ? 0f : west < 0 ? 64f : eastGo; moves[k + 9] = eastRoll; moves[k + 11] = 1f;
            if (west >= 0) fx.Move(moves, 16); else fx.Move(Slot, moves, k);
        }

        /// <summary>The fires that the game shows right now, four numbers for each, the furthest first. They go down with the walls and die in the sand.</summary>
        public int Fires(float[] to, Func<Vector2, Vector2> toFile)
        {
            int n = 0; if (away) return 0;
            foreach (var f in fires)
            {
                if (f.Drawn == null || !f.Drawn.gameObject.activeInHierarchy || n >= 16) continue; float z = f.To.z - sunk, half = f.Half * Mathf.Clamp01(z / 6f + 0.3f); if (sunk > 0f && half < 0.5f) continue;
                var q = toFile(new Vector2(f.To.x, f.To.y)); int i = n++ * 4; to[i] = q.x; to[i + 1] = q.y; to[i + 2] = z; to[i + 3] = half;
            }
            return n;
        }

        public string Report(Func<Vector3, Vector2> place) => $"castle: {(away ? "gone" : "there")}, drawings hidden {roots.Count}, fires {fires.FindAll(f => f.Drawn != null).Count} of {fires.Count}, west {(westT == null ? "?" : place(westT.position).ToString())} still {westGo:F1}, east {(eastT == null ? "?" : place(eastT.position).ToString())} still {eastGo:F1}, sunk {sunk:F0} after {Since:F1} s, scene line {scroll}";
    }
}
