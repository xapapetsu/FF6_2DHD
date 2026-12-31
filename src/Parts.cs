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
    /// "glow x y size" names a drawing that glows from inside, such as the frozen esper. "light name colour" names drawings that wander about and shine on everything near them: colour 1 is pale, 2 is golden.
    /// </summary>
    public sealed class Parts
    {
        sealed class Part { public bool Chest, Door, Gate; public string Name; public float X, Y; public int Before, After; public Box Box; public Moving Moving; public bool Done; }
        readonly List<Part> parts = new List<Part>(); float next; int sent = -1; bool gates; readonly List<(float X, float Y, string Size)> glows = new List<(float, float, string)>(); readonly List<(string Name, int Colour)> lights = new List<(string, int)>();

        sealed class Mover { public int Part; public bool Pull, Met, On; public Vector2 At; public Vector3 Pivot, Axis, Shift; public float Angle, Seconds, T; public string Pose; public Moving Moving; public Person Who; }
        sealed class Bed { public Vector2 At; public Vector3 Feet; public float Back, T, Since; public int Empty, Full, Who, Frame; public Vector2 Last; }
        readonly List<Bed> beds = new List<Bed>(); readonly Dictionary<int, (int frame, Vector2 at)> beside = new Dictionary<int, (int, Vector2)>(); public bool HasBeds => beds.Count > 0;
        readonly List<Mover> movers = new List<Mover>(); readonly float[] moves = new float[48]; float nextMover, born = -1f; public bool HasMovers => movers.Count > 0;

        /// <summary>Null when nothing on the map can change.</summary>
        public static Parts Load(string file)
        {
            if (!File.Exists(file)) return null;
            var s = new Parts(); var c = CultureInfo.InvariantCulture;
            foreach (var line in File.ReadAllLines(file))
            {
                var a = line.Split('#')[0].Split(' ', StringSplitOptions.RemoveEmptyEntries); if (a.Length == 0) continue; if (a[0] == "glow" && a.Length == 4) { s.glows.Add((float.Parse(a[1], c), float.Parse(a[2], c), a[3])); continue; } if (a[0] == "light" && a.Length == 3) { s.lights.Add((a[1], int.Parse(a[2], c))); continue; }
                if (a[0] == "bed" && a.Length == 8) { s.beds.Add(new Bed { At = new Vector2(float.Parse(a[1], c), float.Parse(a[2], c)), Empty = int.Parse(a[3], c), Full = int.Parse(a[4], c), Feet = new Vector3(float.Parse(a[1], c), float.Parse(a[5], c), float.Parse(a[6], c)), Back = float.Parse(a[7], c) }); continue; }
                if (a[0] == "slide" && a.Length == 8) { s.movers.Add(new Mover { Part = int.Parse(a[1], c), At = new Vector2(float.Parse(a[2], c), float.Parse(a[3], c)), Pivot = new Vector3(float.Parse(a[2], c), float.Parse(a[3], c), 0f), Shift = new Vector3(float.Parse(a[4], c), -float.Parse(a[5], c), float.Parse(a[6], c)), Axis = Vector3.right, Seconds = Mathf.Max(0.05f, float.Parse(a[7], c)) }); continue; }
                if (a[0] == "pull" && a.Length == 15) { var f = new float[13]; for (int i = 1; i < 14; i++) f[i - 1] = float.Parse(a[i], c); s.movers.Add(new Mover { Part = (int)f[0], Pull = true, Pivot = new Vector3(f[1], f[2], f[3]), Axis = new Vector3(f[4], f[5], f[6]).normalized, Angle = f[7] * Mathf.Deg2Rad, Shift = new Vector3(f[8], -f[9], f[10]), At = new Vector2(f[11], f[12]), Pose = a[14], Seconds = 0.52f }); continue; }
                if (a.Length != (a[0] == "gate" ? 6 : 5) || (a[0] != "chest" && a[0] != "floor" && a[0] != "door" && a[0] != "gate")) throw new InvalidDataException(file + ": " + line);
                var p = new Part { Chest = a[0] == "chest", Door = a[0] == "door", Gate = a[0] == "gate", Name = a[0] == "gate" ? a[5] : "", Done = a[0] == "gate", X = float.Parse(a[1], c), Y = float.Parse(a[2], c), Before = int.Parse(a[3], c), After = int.Parse(a[4], c) };
                if (p.Before < 1 || p.Before > 15 || p.After < 1 || p.After > 15) throw new InvalidDataException(file + ": parts go from 1 to 15: " + line);
                s.parts.Add(p); s.gates |= p.Gate;
            }
            if (s.movers.Count > 4) throw new InvalidDataException(file + ": only four parts can move"); return s;
        }

        /// <summary>
        /// Where the moving parts are right now, for Fx.Move, or null when nothing on this map moves. toFile: from a place on the original map to the 3D map's own numbers.
        /// Whatever has already happened when the map appears is there at once; only what happens while we look is seen moving.
        /// </summary>
        public float[] Moves(Func<Vector3, Vector2> place, Func<Vector2, Vector2> toFile)
        {
            if (movers.Count == 0) return null; float now = Time.unscaledTime; if (born < 0f) born = now; bool search = false;
            foreach (var m in movers) search |= m.Pull ? !m.On && m.Who == null : m.Moving == null;
            if (search && now >= nextMover)
            {
                nextMover = now + 0.1f; var tiles = UObject.FindObjectsOfType<Moving>(); 
                foreach (var m in movers) if (!m.Pull && m.Moving == null) { float best = 60f; foreach (var t in tiles) { var at = place(t.transform.position); float d = Mathf.Abs(at.x - m.At.x) + Mathf.Abs(at.y - m.At.y); if (d < best) { best = d; m.Moving = t; } } }
                bool pull = false; foreach (var m in movers) pull |= m.Pull && !m.On;
                if (pull) foreach (var p in UObject.FindObjectsOfType<Person>()) { var at = place(p.transform.position); foreach (var m in movers) if (m.Pull && !m.On && m.Who == null && Mathf.Abs(at.x - m.At.x) + Mathf.Abs(at.y - m.At.y) < 20f && (p.GetCurrentAnimKey() ?? "") == m.Pose) { m.Who = p; m.On = true; } }
            }
            float step = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            for (int i = 0; i < movers.Count; i++)
            {
                var m = movers[i]; if (!m.Pull && m.Moving != null) { m.On = m.Moving.IsPlaying || m.Moving.GetElapsedFrame() > 0; if (!m.Met) { m.Met = true; m.T = m.On ? 1f : 0f; } }
                if (m.Pull && m.On && !m.Met) { m.Met = true; if (now - born < 0.35f) m.T = 1f; }
                m.T = Mathf.MoveTowards(m.T, m.On ? 1f : 0f, step / m.Seconds); float k = m.Pull ? Swing(m.T) : m.T * m.T * (3f - 2f * m.T); int o = i * 12; var at = toFile(new Vector2(m.Pivot.x, m.Pivot.y));
                moves[o] = at.x; moves[o + 1] = at.y; moves[o + 2] = m.Pivot.z; moves[o + 3] = m.Part; moves[o + 4] = m.Axis.x; moves[o + 5] = m.Axis.y; moves[o + 6] = m.Axis.z; moves[o + 7] = m.Angle * k; moves[o + 8] = m.Shift.x * k; moves[o + 9] = m.Shift.y * k; moves[o + 10] = m.Shift.z * k;
            }
            return moves;
        }
        /// <summary>A lever that is pulled: it starts slowly, falls with the weight of the one who pulls, and springs back a little twice where it stops, at three fifths of the time.</summary>
        static float Swing(float t) { if (t < 0.6f) { t /= 0.6f; return t * t * (0.35f + 0.65f * t); } t = (t - 0.6f) / 0.4f; return 1f - 0.07f * Mathf.Abs(Mathf.Sin(t * 6.2832f)) * (1f - t); }

        /// <summary>place: where one of the game's objects stands on the original map. Returns what to hide, one bit for each part, or -1 when nothing changed.</summary>
        public int Look(Func<Vector3, Vector2> place)
        {
            if (Time.unscaledTime >= next)
            {
                next = Time.unscaledTime + 1f; bool search = false;
                foreach (var p in parts) search |= !p.Gate && (p.Chest ? p.Box == null : p.Moving == null);
                if (search)
                {
                    foreach (var b in UObject.FindObjectsOfType<Box>()) { var p = Nearest(place(b.transform.position), 14f); if (p != null) p.Box = b; }
                    var near = new Dictionary<Part, float>();
                    foreach (var m in UObject.FindObjectsOfType<Moving>())      // a house can have more of them than parts, so every part looks for its nearest
                    {
                        var at = place(m.transform.position);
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
            foreach (var b in beds) { if (Time.frameCount - b.Frame > 5) { b.T = 0f; b.Who = 0; } hide |= 1 << (b.T > 0.45f ? b.Empty : b.Full); }
            if (hide == sent) return -1; sent = hide; return hide;
        }

        /// <summary>
        /// The flat game puts a sleeper on the bed like anybody else and hides the body behind the blanket. Here whoever rests on a bed lies down in it, and gets up to walk away. 0: stands, 1: lies.
        /// Somebody who is already there when the picture appears lies at once. Call it once a picture for every person. feet: where the feet are then (original map, height), back: how steeply the back leans.
        /// </summary>
        public float Lying(int who, Vector2 at, out Vector3 feet, out float back)
        {
            feet = default; back = 0f; float now = Time.unscaledTime; int frame = Time.frameCount;
            foreach (var b in beds)
            {
                bool on = Mathf.Abs(at.x - b.At.x) < 6f && Mathf.Abs(at.y - b.At.y) < 9f;
                if (on && b.Who == 0) { bool came = beside.TryGetValue(who, out var was) && frame - was.frame < 10 && (at - was.at).magnitude < 12f; b.Who = who; b.Last = at; b.Since = came ? now : now - 9f; b.T = came ? 0f : 1f; }
                if (!on) beside[who] = (frame, at); if (b.Who != who) continue;
                if ((at - b.Last).sqrMagnitude > 0.0025f) { b.Last = at; b.Since = now; }
                if (b.Frame != frame) { b.Frame = frame; b.T = Mathf.MoveTowards(b.T, on && now - b.Since > 0.6f ? 1f : 0f, Mathf.Min(Time.unscaledDeltaTime, 0.05f) / 0.4f); }
                if (b.T <= 0f) { if (!on) b.Who = 0; continue; }
                feet = b.Feet; back = b.Back; return b.T * b.T * (3f - 2f * b.T);
            }
            return 0f;
        }

        /// <summary>Call once a picture, before asking about its drawings. False: this map has no gates.</summary>
        public bool AskGates() { if (gates) foreach (var p in parts) if (p.Gate) p.Done = true; return gates; }

        /// <summary>Most of the game's drawings are only called "Default_00", so a gate can also be known by the size of its picture, such as 48x48.</summary>
        static bool Is(Sprite s, string name) => s.name.Contains(name) || (s.texture != null && s.texture.name.Contains(name)) || $"{s.rect.width:F0}x{s.rect.height:F0}" == name;

        /// <summary>Is this visible drawing, which stands there on the original map, a gate that we have in 3D?</summary>
        public bool IsGate(SpriteRenderer r, Vector2 at)
        {
            foreach (var p in parts) if (p.Gate && Mathf.Abs(p.X - at.x) + Mathf.Abs(p.Y - at.y) < 34f && Is(r.sprite, p.Name)) { p.Done = false; return true; }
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
            foreach (var m in movers) t += $"\n  {(m.Pull ? "pull" : "slide")} part {m.Part} at {m.At} found {(m.Pull ? m.Who != null : m.Moving != null)} on {m.On} moved {m.T:F2}";
            if (movers.Count > 0) foreach (var p in UObject.FindObjectsOfType<Person>()) t += $"\n  game person at {place(p.transform.position)} '{p.GetCurrentAnimKey()}'";
            foreach (var b in UObject.FindObjectsOfType<Box>()) t += $"\n  game chest at {place(b.transform.position)} object {(b.Property == null ? -1 : b.Property.ObjectId)} open {b.isOpen}";
            foreach (var m in UObject.FindObjectsOfType<Moving>()) t += $"\n  game moving tiles at {place(m.transform.position)} raw {m.transform.position} object {(m.Property == null ? -1 : m.Property.ObjectId)} playing {m.IsPlaying} frame {m.GetElapsedFrame()} key '{m.GetCurrentAnimKey()}'";
            return t;
        }
    }
}
