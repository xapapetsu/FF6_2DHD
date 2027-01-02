using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using Box = Last.Entity.Field.FieldTresureBox;
using Moving = Last.Entity.Field.FieldTileAnimRegionEntity;
using Person = Last.Entity.Field.FieldCharaEntity;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>
    /// Things on a rebuilt map that look different once something has happened: the lid of a chest, a floor that breaks. The 3D map holds both looks, and this decides
    /// which one is drawn, by asking the game's own objects. The table is written by target/mine_heights.py or room_heights.py: what, place on the original map, part
    /// before, part after. A door is a moving picture in the flat game just like the floor, but nobody falls through it. A gate is a drawing that the game takes away;
    /// its line ends with a piece of the drawing's name or with the size of its picture. The 3D gate stands as long as the drawing is there, and the drawing itself is not shown.
    /// "slide part x y east south up seconds" moves a part for as long as the game's own moving picture at x y shows something else than its first frame, such as the rock before a hidden way out.
    /// "pull part x y z, axis x y z, degrees, east south up, person x y, pose" turns a part (a lever) around an axis and slides it (its chain) when somebody at that place takes this pose, until the map is left.
    /// "swing part x y, hinge x y z, degrees, seconds, reach" is a door outside that turns on its hinge while the game's own door at x y stands open, and closes behind whoever came out of the house. All doors
    /// of a town can be the same part: only what is not further from the hinge than its reach turns with it. "spin part x y z, axis x y z, degrees a second, reach" is a wheel that never stops, "chain part x y z, way x y z, units a second, reach"
    /// a chain that runs for ever: its links are as far apart as the way is long. The renderer moves sixteen things at a time, so a map can have more wheels than that: only those near the player turn.
    /// "pump part x y z, east south up, seconds, phase (0 to 1), reach" goes back and forth that far, "sway part x y z, axis x y z, degrees, seconds, reach" is a needle that trembles to both sides. "rush x y, arrival x y, seconds": all machinery runs
    /// faster while somebody stands at x y, and when the map begins with the player at the second place it is still fast and calms down in that time. The pose * in a pull line means: anybody but the player, whatever they do there.
    /// "fall x, from y, to y, height, speed (units a second), pose": the flat game shows a fall as a slide down the map from one y to the other; in 3D whoever does that in this pose drops from the height onto the second place.
    /// "from column row": the game cuts this map out of a larger sheet and this is the first tile it uses, such as for the rooms of Figaro Castle.
    /// The line in maps.txt can say it too ("| from 73 4"), for a second map that is cut out in another way.
    /// "sink part x y depth pictures name" goes together with a gate: when the game shows the pictures of its drawing in which it goes down (name_00, name_01 ...), the 3D part goes down with them, to this depth at the last one. Figaro Castle on the world map.
    /// "rest marks": all machinery stands still as long as these marks of the story are set, and those with a ! in front are not. With several such lines one is enough. It comes to a stop and starts again slowly.
    /// "glow x y size" names a drawing that glows from inside, such as the frozen esper. "light name colour" names drawings that wander about and shine on everything near them: colour 1 is pale, 2 is golden.
    /// </summary>
    public sealed class Parts
    {
        sealed class Part { public bool Chest, Door, Gate; public string Name; public float X, Y; public int Before, After; public Box Box; public Moving Moving; public bool Done; }
        readonly List<Part> parts = new List<Part>(); float next; int sent = -1, sorted = -1; bool gates; readonly List<(float X, float Y, string Size)> glows = new List<(float, float, string)>(); readonly List<(string Name, int Colour)> lights = new List<(string, int)>();

        sealed class Mover { public int Part; public bool Sink, Pull, Swing, Spin, Chain, Pump, Sway, Met, On; public Vector2 At; public Vector3 Pivot, Axis, Shift; public float Angle, Seconds, T, Reach, From, Until, Far, Phase; public string Pose; public Moving Moving; public Person Who; }
        sealed class Fall { public float X, From, To, Height, Speed, Y, T; public string Pose; public int Frame = -9; }
        /// <summary>Where the part of the sheet begins that the game uses as this map, in its own pixels.</summary>
        public Vector2 From;
        readonly List<Fall> falls = new List<Fall>(); public bool HasFalls => falls.Count > 0;
        readonly List<Moving> tiles = new List<Moving>(); readonly List<Box> boxes = new List<Box>(); readonly List<(Person p, Transform t)> persons = new List<(Person, Transform)>(); int met = -1; float nextMeet;
        sealed class Bed { public Vector2 At; public Vector3 Feet; public float Back, T; public int Empty, Full, Who, Frame; }
        readonly List<Bed> beds = new List<Bed>(); readonly Dictionary<int, (int frame, Vector2 at)> beside = new Dictionary<int, (int, Vector2)>(); public bool HasBeds => beds.Count > 0;
        public const int Most = 16; readonly List<Mover> movers = new List<Mover>(); int fixedOnes; List<Mover> near = new List<Mover>(); readonly List<Mover> shown = new List<Mover>();
        /// <summary>The doors that stand open right now: the middle of the threshold on the original map, its height, and how far they are open. Light falls out of them.</summary>
        public readonly List<(Vector3 at, float open)> Open = new List<(Vector3, float)>(); readonly float[] moves = new float[Most * 12]; float born = -1f, lastY = -1e9f, clock, haste; (Vector2 at, Vector2 arrival, float seconds)? rush; readonly List<string[]> rests = new List<string[]>(); float power = 1f, asked = -9f; bool still; public bool HasMovers => movers.Count > 0;

        /// <summary>Null when nothing on the map can change.</summary>
        public static Parts Load(string file)
        {
            if (!File.Exists(file)) return null;
            var s = new Parts(); var c = CultureInfo.InvariantCulture;
            foreach (var line in File.ReadAllLines(file))
            {
                var a = line.Split('#')[0].Split(' ', StringSplitOptions.RemoveEmptyEntries); if (a.Length == 0) continue; if (a[0] == "glow" && a.Length == 4) { s.glows.Add((float.Parse(a[1], c), float.Parse(a[2], c), a[3])); continue; } if (a[0] == "light" && a.Length == 3) { s.lights.Add((a[1], int.Parse(a[2], c))); continue; }
                if (a[0] == "from" && a.Length == 3) { s.From = new Vector2(float.Parse(a[1], c), float.Parse(a[2], c)) * 16f; continue; }
                if (a[0] == "bed" && a.Length == 8) { s.beds.Add(new Bed { At = new Vector2(float.Parse(a[1], c), float.Parse(a[2], c)), Empty = int.Parse(a[3], c), Full = int.Parse(a[4], c), Feet = new Vector3(float.Parse(a[1], c), float.Parse(a[5], c), float.Parse(a[6], c)), Back = float.Parse(a[7], c) }); continue; }
                if (a[0] == "slide" && a.Length == 8) { s.movers.Add(new Mover { Part = int.Parse(a[1], c), At = new Vector2(float.Parse(a[2], c), float.Parse(a[3], c)), Pivot = new Vector3(float.Parse(a[2], c), float.Parse(a[3], c), 0f), Shift = new Vector3(float.Parse(a[4], c), -float.Parse(a[5], c), float.Parse(a[6], c)), Axis = Vector3.right, Seconds = Mathf.Max(0.05f, float.Parse(a[7], c)) }); continue; }
                if (a[0] == "pull" && a.Length == 15) { var f = new float[13]; for (int i = 1; i < 14; i++) f[i - 1] = float.Parse(a[i], c); s.movers.Add(new Mover { Part = (int)f[0], Pull = true, Pivot = new Vector3(f[1], f[2], f[3]), Axis = new Vector3(f[4], f[5], f[6]).normalized, Angle = f[7] * Mathf.Deg2Rad, Shift = new Vector3(f[8], -f[9], f[10]), At = new Vector2(f[11], f[12]), Pose = a[14], Seconds = 0.52f }); continue; }
                if (a[0] == "sink" && a.Length == 7) { s.movers.Add(new Mover { Part = int.Parse(a[1], c), Sink = true, At = new Vector2(float.Parse(a[2], c), float.Parse(a[3], c)), Pivot = new Vector3(float.Parse(a[2], c), float.Parse(a[3], c), 0f), Axis = Vector3.right, Shift = new Vector3(0f, 0f, -float.Parse(a[4], c)), Seconds = Mathf.Max(1f, float.Parse(a[5], c) - 1f), Pose = a[6] + "_" }); continue; }
                if (a[0] == "rest" && a.Length > 1) { s.rests.Add(a); continue; }
                if (a[0] == "swing" && a.Length == 10) { s.movers.Add(new Mover { Part = int.Parse(a[1], c), Swing = true, At = new Vector2(float.Parse(a[2], c), float.Parse(a[3], c)), Pivot = new Vector3(float.Parse(a[4], c), float.Parse(a[5], c), float.Parse(a[6], c)), Axis = Vector3.forward, Angle = float.Parse(a[7], c) * Mathf.Deg2Rad, Seconds = Mathf.Max(0.05f, float.Parse(a[8], c)), Reach = float.Parse(a[9], c) }); continue; }
                if (a[0] == "spin" && a.Length == 10) { s.movers.Add(new Mover { Part = int.Parse(a[1], c), Spin = true, Pivot = new Vector3(float.Parse(a[2], c), float.Parse(a[3], c), float.Parse(a[4], c)), Axis = new Vector3(float.Parse(a[5], c), float.Parse(a[6], c), float.Parse(a[7], c)).normalized, Angle = float.Parse(a[8], c) * Mathf.Deg2Rad, Reach = float.Parse(a[9], c), Seconds = 1f }); continue; }
                if (a[0] == "chain" && a.Length == 10) { var way = new Vector3(float.Parse(a[5], c), float.Parse(a[6], c), float.Parse(a[7], c)); s.movers.Add(new Mover { Part = int.Parse(a[1], c), Spin = true, Chain = true, Pivot = new Vector3(float.Parse(a[2], c), float.Parse(a[3], c), float.Parse(a[4], c)), Axis = Vector3.right, Shift = way, Angle = float.Parse(a[8], c) / way.magnitude, Reach = float.Parse(a[9], c), Seconds = 1f }); continue; }
                if ((a[0] == "pump" || a[0] == "sway") && a.Length == 11)
                {
                    var f = new float[10]; for (int i = 1; i < 11; i++) f[i - 1] = float.Parse(a[i], c); var way = new Vector3(f[4], f[5], f[6]); bool pump = a[0] == "pump"; if (f[pump ? 7 : 8] <= 0f) throw new InvalidDataException(file + ": " + line);
                    s.movers.Add(new Mover { Part = (int)f[0], Spin = true, Pump = pump, Sway = !pump, Pivot = new Vector3(f[1], f[2], f[3]), Axis = pump ? Vector3.right : way.normalized, Shift = pump ? new Vector3(way.x, -way.y, way.z) : Vector3.zero, Angle = pump ? 0f : f[7] * Mathf.Deg2Rad, Seconds = f[pump ? 7 : 8], Phase = pump ? f[8] : 0f, Reach = f[9] }); continue;
                }
                if (a[0] == "rush" && a.Length == 6) { s.rush = (new Vector2(float.Parse(a[1], c), float.Parse(a[2], c)), new Vector2(float.Parse(a[3], c), float.Parse(a[4], c)), Mathf.Max(0.1f, float.Parse(a[5], c))); continue; }
                if (a[0] == "fall" && a.Length == 7) { s.falls.Add(new Fall { X = float.Parse(a[1], c), From = float.Parse(a[2], c), To = float.Parse(a[3], c), Height = float.Parse(a[4], c), Speed = float.Parse(a[5], c), Pose = a[6] }); continue; }
                if (a.Length != (a[0] == "gate" ? 6 : 5) || (a[0] != "chest" && a[0] != "floor" && a[0] != "door" && a[0] != "gate")) throw new InvalidDataException(file + ": " + line);
                var p = new Part { Chest = a[0] == "chest", Door = a[0] == "door", Gate = a[0] == "gate", Name = a[0] == "gate" ? a[5] : "", Done = a[0] == "gate", X = float.Parse(a[1], c), Y = float.Parse(a[2], c), Before = int.Parse(a[3], c), After = int.Parse(a[4], c) };
                if (p.Before < 1 || p.Before > 15 || p.After < 1 || p.After > 15) throw new InvalidDataException(file + ": parts go from 1 to 15: " + line);
                s.parts.Add(p); s.gates |= p.Gate;
            }
            s.fixedOnes = s.movers.FindAll(m => !m.Spin && !m.Swing).Count; s.movers.Sort((m, n) => (m.Spin || m.Swing ? 1 : 0) - (n.Spin || n.Swing ? 1 : 0)); if (s.fixedOnes > 8) throw new InvalidDataException(file + ": only 8 parts can slide or be pulled"); s.near = s.movers.GetRange(s.fixedOnes, s.movers.Count - s.fixedOnes); return s;
        }

        /// <summary>The game keeps a list of everything on the map that can change. It is read when it has grown or shrunk, and once in a while.</summary>
        void Meet()
        {
            float now = Time.unscaledTime; var list = Last.Management.EntityManager.Instance?.registerEntityList; int n = list == null ? 0 : list.Count; if (n == met && now < nextMeet) return;
            long from = Cost.Start(); met = n; nextMeet = now + 3f; tiles.Clear(); boxes.Clear(); persons.Clear();
            for (int i = 0; i < n; i++)
            {
                var e = list[i]; if (e == null) continue; var m = e.TryCast<Moving>(); if (m != null) { tiles.Add(m); continue; } var b = e.TryCast<Box>(); if (b != null) { boxes.Add(b); continue; } var p = e.TryCast<Person>(); if (p != null) persons.Add((p, p.transform));
            }
            Cost.Stop("things that can change", from);
        }

        /// <summary>
        /// Where the moving parts are right now, for Fx.Move, or null when nothing on this map moves. toFile: from a place on the original map to the 3D map's own numbers. player: where the player is on the original map.
        /// Whatever has already happened when the map appears is there at once; only what happens while we look is seen moving. count: how many parts there are.
        /// </summary>
        public float[] Moves(Func<Vector3, Vector2> place, Func<Vector2, Vector2> toFile, Vector2 player, out int count)
        {
            count = 0; if (movers.Count == 0) return null; float now = Time.unscaledTime; bool begins = born < 0f; if (begins) born = now; Meet();
            foreach (var m in movers)
            {
                if (m.Spin || m.Pull || m.Sink || m.Moving != null) continue;
                float best = m.Swing ? 20f : 60f, up = m.Swing ? 32f : 0f; foreach (var t in tiles) { if (t == null) continue; var at = place(t.transform.position); float d = Mathf.Abs(at.x - m.At.x) + Mathf.Abs(at.y + up - m.At.y);      // a door's tiles have their middle two rows above its step
                    if (d < best) { best = d; m.Moving = t; } }
            }
            foreach (var m in movers)
            {
                if (!m.Pull || m.On) continue;
                foreach (var (p, t) in persons) { if (p == null || t == null) continue; var at = place(t.position); if (Mathf.Abs(at.x - m.At.x) + Mathf.Abs(at.y - m.At.y) < (m.Pose == "*" ? 9f : 20f) && (m.Pose == "*" ? (at - player).sqrMagnitude > 16f : (p.GetCurrentAnimKey() ?? "") == m.Pose)) { m.Who = p; m.On = true; break; } }
            }
            float step = Mathf.Min(Time.unscaledDeltaTime, 0.05f); Open.Clear(); float run = now;
            if (rests.Count > 0)
            {
                if (now - asked > 0.5f) { asked = now; still = false; foreach (var r in rests) { bool holds = true; for (int i = 1; i < r.Length; i++) holds &= r[i][0] == '!' ? !Story.Has(r[i].Substring(1)) : Story.Has(r[i]); still |= holds; } }
                power = begins ? (still ? 0f : 1f) : Mathf.MoveTowards(power, still ? 0f : 1f, step / 4f);
            }
            if (rush != null)
            {
                var (there, arrival, calm) = rush.Value; if (begins) haste = (player - arrival).magnitude < 24f ? 1f : 0f; bool busy = false;
                foreach (var (p, t) in persons) { if (p == null || t == null) continue; var at = place(t.position); if ((at - there).magnitude < 9f && (at - player).sqrMagnitude > 16f) { busy = true; break; } }
                haste = Mathf.MoveTowards(haste, busy ? 1f : 0f, step / (busy ? 1.5f : calm)); clock += Time.unscaledDeltaTime * (1f + 2.5f * Soft(haste)) * Soft(power); run = clock;
            }
            else if (rests.Count > 0) { clock += Time.unscaledDeltaTime * Soft(power); run = clock; } bool north = player.y < lastY - 0.01f; lastY = player.y;
            foreach (var m in movers)
            {
                if (m.Spin) continue; if (m.Sink) { m.T = Mathf.Abs(m.Reach - m.T) > 0.3f ? m.Reach : Mathf.MoveTowards(m.T, m.Reach, step * 2f); continue; }      // a little smoother than the pictures. It can also be somewhere else all at once, when it comes up in another desert
                if (m.Swing && begins && Mathf.Abs(player.x - m.At.x) < 10f && player.y > m.At.y - 4f && player.y < m.At.y + 48f) { m.Met = true; m.T = 1f; m.Until = now + 1.1f; }      // somebody has just come out of this door
                if (!m.Pull && m.Moving != null) { m.On = m.Moving.IsPlaying || m.Moving.GetElapsedFrame() > 0; if (!m.Met) { m.Met = true; m.T = m.On ? 1f : 0f; } }
                if (m.Pull && m.On && !m.Met) { m.Met = true; if (now - born < 0.35f) m.T = 1f; }
                if (m.Swing && north && Mathf.Abs(player.x - m.At.x) < 10f && player.y < m.At.y + 27f && player.y > m.At.y - 12f) m.Until = now + 0.6f;                      // or goes in
                if (m.Swing && Steps.Tell != null && (m.On || m.T > 0f)) Steps.Tell($"door,{Time.frameCount},{now:F3},{m.At.x:F0},{m.At.y:F0},{m.On},{m.T:F2},{player.y:F1}");
                bool opens = m.On || now < m.Until; m.T = Mathf.MoveTowards(m.T, opens ? 1f : 0f, step / (!m.Swing ? m.Seconds : opens ? m.Seconds * 0.55f : m.Seconds * 2f));      // a door is wide open before somebody is in it, and falls shut slowly
                if (m.Swing && m.T > 0f) Open.Add((new Vector3(m.At.x, m.Pivot.y, m.Pivot.z), Soft(m.T)));
            }
            // What slides or is pulled keeps its place in the list. The rest is filled up with open doors and with the wheels around the player.
            shown.Clear(); for (int i = 0; i < fixedOnes; i++) shown.Add(movers[i]);
            foreach (var m in near) m.Far = m.Swing ? (m.T > 0f ? -1f : 1e9f) : new Vector2(m.Pivot.x - player.x, (m.Pivot.y - player.y) * 0.8f).sqrMagnitude; near.Sort((m, n) => m.Far.CompareTo(n.Far));
            foreach (var m in near) if (shown.Count < Most && m.Far < 1e9f) shown.Add(m);
            count = shown.Count;
            for (int i = 0; i < count; i++)
            {
                var m = shown[i]; float k = m.Spin ? 1f : m.Pull ? Swing(m.T) : m.Sink ? m.T : Soft(m.T), turn = m.Angle * k; if (m.Chain) { k = m.Angle * run % 1f; turn = 0f; } else if (m.Pump) { k = 0.5f - 0.5f * Mathf.Cos((run / m.Seconds + m.Phase) % 1f * Mathf.PI * 2f); turn = 0f; } else if (m.Sway) { float u = run * Mathf.PI * 2f / m.Seconds; turn = m.Angle * (0.7f * Mathf.Sin(u) + 0.3f * Mathf.Sin(u * 2.7f)); } else if (m.Spin) turn = m.Angle * (run % (Mathf.PI * 2f / Mathf.Max(0.01f, Mathf.Abs(m.Angle))));
                int o = i * 12; var to = toFile(new Vector2(m.Pivot.x, m.Pivot.y)); moves[o] = to.x; moves[o + 1] = to.y; moves[o + 2] = m.Pivot.z; moves[o + 3] = m.Part + (m.Sink ? 0f : m.Reach * 0.001f); moves[o + 4] = m.Axis.x; moves[o + 5] = m.Axis.y; moves[o + 6] = m.Axis.z; moves[o + 7] = turn; moves[o + 8] = m.Shift.x * k; moves[o + 9] = m.Shift.y * k; moves[o + 10] = m.Shift.z * k; moves[o + 11] = m.Swing || m.Spin ? 1f : 0f;
            }
            for (int i = count; i < last; i++) Array.Clear(moves, i * 12, 12); int all = Math.Max(count, last); last = count; count = all;      // a place that is free again has to be handed over once more, empty
            return moves;
        }
        int last; static float Soft(float t) => t * t * (3f - 2f * t);

        /// <summary>Is somebody at this place falling in from above? south: how much further down the map they will land; up: how high above that place they are.</summary>
        public bool Drops(Vector2 at, Func<string> pose, out float south, out float up)
        {
            south = up = 0f;
            foreach (var f in falls)
            {
                if (Mathf.Abs(at.x - f.X) >= 5f || at.y <= f.From - 10f || at.y >= f.To - 0.5f || (pose() ?? "") != f.Pose) continue; int frame = Time.frameCount; float now = Time.unscaledTime;
                if (frame - f.Frame > 3) f.Y = at.y; else if (frame != f.Frame) { float dt = Mathf.Min(now - f.T, 0.05f); f.Y = Mathf.Min(f.Y + f.Speed * dt + (at.y - f.Y) * Mathf.Min(1f, 4f * dt), f.To); }      // the game moves them in jerks, tile by tile. A fall has none
                f.Frame = frame; f.T = now; float k = Mathf.Clamp01((f.Y - f.From) / (f.To - f.From)); south = f.To - at.y; up = f.Height * (1f - k * k); return true;
            }
            return false;
        }
        /// <summary>A lever that is pulled: it starts slowly, falls with the weight of the one who pulls, and springs back a little twice where it stops, at three fifths of the time.</summary>
        static float Swing(float t) { if (t < 0.6f) { t /= 0.6f; return t * t * (0.35f + 0.65f * t); } t = (t - 0.6f) / 0.4f; return 1f - 0.07f * Mathf.Abs(Mathf.Sin(t * 6.2832f)) * (1f - t); }

        /// <summary>place: where one of the game's objects stands on the original map. Returns what to hide, one bit for each part, or -1 when nothing changed.</summary>
        public int Look(Func<Vector3, Vector2> place)
        {
            Meet(); if (met != sorted || Time.unscaledTime >= next)
            {
                sorted = met; next = Time.unscaledTime + 1f; bool search = false; foreach (var p in parts) search |= !p.Gate && (p.Chest ? p.Box == null : p.Moving == null);
                if (search)
                {
                    foreach (var b in boxes) if (b != null) { var p = Nearest(place(b.transform.position), 14f); if (p != null) p.Box = b; }
                    var near = new Dictionary<Part, float>();
                    foreach (var m in tiles)                                   // a house can have more of them than parts, so every part looks for its nearest
                    {
                        if (m == null) continue; var at = place(m.transform.position);
                        foreach (var p in parts) if (!p.Chest && !p.Gate) { float d = Mathf.Abs(p.X - at.x) + Mathf.Abs(p.Y - at.y); if (d < (near.TryGetValue(p, out float best) ? best : 60f)) { near[p] = d; p.Moving = m; } }
                    }
                }
            }
            int hide = 0;
            foreach (var p in parts)
            {
                if (p.Chest) { if (p.Box != null) p.Done = p.Box.isOpen; }
                else if (!p.Gate && p.Moving != null) p.Done = p.Moving.IsPlaying || p.Moving.GetElapsedFrame() > 0;
                hide |= 1 << (p.Done ? p.Before : p.After);
            }
            foreach (var b in beds) { if (Time.frameCount - b.Frame > 12) { b.T = 0f; b.Who = 0; } hide |= 1 << (b.T > 0.45f ? b.Empty : b.Full); }
            if (hide == sent) return -1; sent = hide; return hide;
        }

        /// <summary>How far somebody has come from the floor beside a bed (0) onto it (1). The next place to stand is 16 away.</summary>
        static float Into(Bed b, Vector2 at) => Mathf.Clamp01((14.5f - Mathf.Abs(at.x - b.At.x)) / 8.5f) * Mathf.Clamp01((14.5f - Mathf.Abs(at.y - b.At.y)) / 5.5f);
        static bool On(Bed b, Vector2 at) => Mathf.Abs(at.x - b.At.x) < 6f && Mathf.Abs(at.y - b.At.y) < 9f;
        /// <summary>Call once a picture before Lying, with everybody who is there. When a story scene swaps the sleeper for another drawing of the same person, that one goes on sleeping.</summary>
        public void Sleepers(List<(int who, Vector2 at)> there)
        {
            foreach (var b in beds) { if (b.Who == 0 || there.Exists(g => g.who == b.Who)) continue; foreach (var g in there) if (On(b, g.at)) { b.Who = g.who; break; } }
        }

        /// <summary>
        /// The flat game puts a sleeper on the bed like anybody else and hides the body behind the blanket. Here whoever steps over the edge of a bed climbs in and lies down in it, and gets up on the way out. 0: stands, 1: lies.
        /// Somebody who is already there when the picture appears lies at once. Call it once a picture for every person. feet: where the feet are then (original map, height), back: how steeply the back leans.
        /// </summary>
        public float Lying(int who, Vector2 at, out Vector3 feet, out float back)
        {
            feet = default; back = 0f; int frame = Time.frameCount;
            foreach (var b in beds)
            {
                float into = Into(b, at); bool on = into > 0f;
                if (on && b.Who == 0) { bool came = beside.TryGetValue(who, out var was) && frame - was.frame < 10 && (at - was.at).magnitude < 12f; b.Who = who; b.T = came ? 0f : into; }
                if (!on) beside[who] = (frame, at); if (b.Who != who) { if (on && b.T >= 1f && Time.frameCount - b.Frame < 3) { feet = b.Feet; back = b.Back; return 1f; } continue; }      // for a moment both drawings of the same sleeper can be there
                if (b.Frame != frame) { b.Frame = frame; b.T = Mathf.MoveTowards(b.T, into, Mathf.Min(Time.unscaledDeltaTime, 0.05f) / 0.2f); }
                if (b.T <= 0f) { if (!on) b.Who = 0; continue; }
                feet = b.Feet; back = b.Back; return b.T * b.T * (3f - 2f * b.T);
            }
            return 0f;
        }

        /// <summary>Call once a picture, before asking about its drawings. False: this map has no gates.</summary>
        public bool AskGates() { if (gates) foreach (var p in parts) if (p.Gate) p.Done = true; return gates; }

        /// <summary>Most of the game's drawings are only called "Default_00", so a gate can also be known by the size of its picture, such as 48x48.</summary>
        static bool Is(Sprite s, string name) => s.name.Contains(name) || (s.texture != null && s.texture.name.Contains(name)) || $"{s.rect.width:F0}x{s.rect.height:F0}" == name;

        /// <summary>The number in the name of a picture: 7 in "Hidding_07(Clone)". 0 when the name begins in another way.</summary>
        static int Number(string name, string pose) { int n = 0; if (name.StartsWith(pose)) for (int i = pose.Length; i < name.Length && char.IsDigit(name[i]); i++) n = n * 10 + name[i] - '0'; return n; }

        /// <summary>The game's own dust around a castle that dives is a flat picture that hangs in the air. While it is there, clouds of sand well up around the 3D walls instead. True: this was such a dust.</summary>
        public bool Stir(float x, float y)
        {
            foreach (var m in movers) if (m.Sink && Mathf.Abs(x - m.At.x) + Mathf.Abs(y - m.At.y) < 24f) { float now = Time.unscaledTime; if (now > m.Until + 0.2f) m.From = now; m.Until = now; return true; }
            return false;
        }
        /// <summary>Does something here stir up sand?</summary>
        public bool Dives { get { foreach (var m in movers) if (m.Sink) return true; return false; } }
        /// <summary>The clouds of sand for Fx.Smoke: the place, and a number for each cloud plus its age from 0 to 1. Returns how many.</summary>
        public int Sand(float[] to, Func<Vector2, Vector2> toFile, Func<Vector2, float> ground)
        {
            const float Life = 1.25f; int n = 0; float now = Time.unscaledTime;
            foreach (var m in movers)
            {
                if (!m.Sink || now > m.Until + Life) continue;
                for (int i = 0; i < 16 && n < 16; i++)
                {
                    float u = now / Life + i / 16f; int round = (int)u; float age = u - round, born = now - age * Life, a = (i * 0.618034f + round * 0.37f) * Mathf.PI * 2f; if (born < m.From || born > m.Until) continue;
                    var at = new Vector2(m.At.x + Mathf.Cos(a) * 23f, m.At.y + 1f + Mathf.Sin(a) * 15f); var f = toFile(at); int k = n++ * 4; to[k] = f.x; to[k + 1] = f.y; to[k + 2] = ground(at); to[k + 3] = 1 + (i * 7 + round * 3) % 29 + Mathf.Min(age, 0.999f);
                }
            }
            return n;
        }

        /// <summary>Is this visible drawing, which stands there on the original map, a gate that we have in 3D?</summary>
        public bool IsGate(SpriteRenderer r, Vector2 at)
        {
            foreach (var p in parts) if (p.Gate && Mathf.Abs(p.X - at.x) + Mathf.Abs(p.Y - at.y) < 34f && Is(r.sprite, p.Name)) { p.Done = false; foreach (var m in movers) if (m.Sink && m.Part == p.Before) m.Reach = Mathf.Clamp01(Number(r.sprite.name, m.Pose) / m.Seconds); return true; }
            return false;
        }

        /// <summary>0: this drawing is no wandering light. 1: a pale one, 2: a golden one.</summary>
        public int Light(SpriteRenderer r) { foreach (var l in lights) if (Is(r.sprite, l.Name)) return l.Colour; return 0; }
        public bool HasLights => lights.Count > 0;

        public bool HasGlows => glows.Count > 0;
        public bool Glows(SpriteRenderer r, Vector2 at) { foreach (var g in glows) if (Mathf.Abs(g.X - at.x) + Mathf.Abs(g.Y - at.y) < 34f && Is(r.sprite, g.Size)) return true; return false; }

        /// <summary>
        /// Is somebody on the middle of a floor that has broken? The flat game shows the fall by sliding the person three tiles south from there, underneath the floor;
        /// the 3D view lets the person drop instead (TestRig.Falling). middle: how far south the middle of the hole is.
        /// </summary>
        public bool OnHole(Vector2 at, out float middle)
        {
            middle = 0f;
            foreach (var p in parts) if (!p.Chest && !p.Door && !p.Gate && p.Done && Mathf.Abs(at.x - p.X) < 14f && at.y > p.Y - 10f && at.y < p.Y + 2f) { middle = p.Y; return true; }
            return false;
        }
        /// <summary>How deep somebody is after sliding that far: slow at first, then faster, 100 units after three tiles.</summary>
        public static float Drop(float slid) => slid <= 0f ? 0f : 100f * MathF.Pow(Mathf.Min(slid, 48f) / 48f, 1.5f);

        Part Nearest(Vector2 at, float reach)
        {
            Part found = null; foreach (var p in parts) { if (!p.Chest) continue; float d = Mathf.Abs(p.X - at.x) + Mathf.Abs(p.Y - at.y); if (d < reach) { reach = d; found = p; } }
            return found;
        }

        public string Report(Func<Vector3, Vector2> place)
        {
            var t = "hidden now " + Convert.ToString(Math.Max(sent, 0), 2);
            foreach (var p in parts) t += $"\n  {(p.Chest ? "chest" : p.Door ? "door" : p.Gate ? "gate" : "floor")} {p.X},{p.Y} found {(p.Chest ? p.Box != null : p.Gate ? !p.Done : p.Moving != null)} changed {p.Done}";
            foreach (var b in beds) t += $"\n  bed at {b.At} person {b.Who:X} lies {b.T:F2}";
            foreach (var m in movers) t += $"\n  {(m.Pull ? "pull" : m.Swing ? "swing" : m.Chain ? "chain" : m.Pump ? "pump" : m.Sway ? "sway" : m.Spin ? "spin" : "slide")} part {m.Part} at {m.At} found {(m.Pull ? m.Who != null : m.Moving != null)} on {m.On} moved {m.T:F2}"; t += $"\n  the game's list: {met} things, {tiles.Count} moving tiles, {boxes.Count} chests, {persons.Count} persons";
            if (movers.Count > 0) foreach (var p in UObject.FindObjectsOfType<Person>()) t += $"\n  game person at {place(p.transform.position)} '{p.GetCurrentAnimKey()}'";
            foreach (var b in UObject.FindObjectsOfType<Box>()) t += $"\n  game chest at {place(b.transform.position)} object {(b.Property == null ? -1 : b.Property.ObjectId)} open {b.isOpen}";
            foreach (var m in UObject.FindObjectsOfType<Moving>()) t += $"\n  game moving tiles at {place(m.transform.position)} raw {m.transform.position} object {(m.Property == null ? -1 : m.Property.ObjectId)} playing {m.IsPlaying} frame {m.GetElapsedFrame()} key '{m.GetCurrentAnimKey()}'";
            return t;
        }
    }
}
