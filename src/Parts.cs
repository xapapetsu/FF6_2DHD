using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using Box = Last.Entity.Field.FieldTresureBox;
using Moving = Last.Entity.Field.FieldTileAnimRegionEntity;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>
    /// Things on a rebuilt map that look different once something has happened: the lid of a chest, a floor that breaks. The 3D map holds both looks, and this decides
    /// which one is drawn, by asking the game's own objects. The table is written by target/mine_heights.py or room_heights.py: what, place on the original map, part
    /// before, part after. A door is a moving picture in the flat game just like the floor, but nobody falls through it. A gate is a drawing that the game takes away;
    /// its line ends with a piece of the drawing's name or with the size of its picture. The 3D gate stands as long as the drawing is there, and the drawing itself is not shown.
    /// "glow x y size" names a drawing that glows from inside, such as the frozen esper. "light name colour" names drawings that wander about and shine on everything near them: colour 1 is pale, 2 is golden.
    /// </summary>
    public sealed class Parts
    {
        sealed class Part { public bool Chest, Door, Gate; public string Name; public float X, Y; public int Before, After; public Box Box; public Moving Moving; public bool Done; }
        readonly List<Part> parts = new List<Part>(); float next; int sent = -1; bool gates; readonly List<(float X, float Y, string Size)> glows = new List<(float, float, string)>(); readonly List<(string Name, int Colour)> lights = new List<(string, int)>();

        /// <summary>Null when nothing on the map can change.</summary>
        public static Parts Load(string file)
        {
            if (!File.Exists(file)) return null;
            var s = new Parts(); var c = CultureInfo.InvariantCulture;
            foreach (var line in File.ReadAllLines(file))
            {
                var a = line.Split('#')[0].Split(' ', StringSplitOptions.RemoveEmptyEntries); if (a.Length == 0) continue; if (a[0] == "glow" && a.Length == 4) { s.glows.Add((float.Parse(a[1], c), float.Parse(a[2], c), a[3])); continue; } if (a[0] == "light" && a.Length == 3) { s.lights.Add((a[1], int.Parse(a[2], c))); continue; }
                if (a.Length != (a[0] == "gate" ? 6 : 5) || (a[0] != "chest" && a[0] != "floor" && a[0] != "door" && a[0] != "gate")) throw new InvalidDataException(file + ": " + line);
                var p = new Part { Chest = a[0] == "chest", Door = a[0] == "door", Gate = a[0] == "gate", Name = a[0] == "gate" ? a[5] : "", Done = a[0] == "gate", X = float.Parse(a[1], c), Y = float.Parse(a[2], c), Before = int.Parse(a[3], c), After = int.Parse(a[4], c) };
                if (p.Before < 1 || p.Before > 15 || p.After < 1 || p.After > 15) throw new InvalidDataException(file + ": parts go from 1 to 15: " + line);
                s.parts.Add(p); s.gates |= p.Gate;
            }
            return s;
        }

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
            if (hide == sent) return -1; sent = hide; return hide;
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
            foreach (var b in UObject.FindObjectsOfType<Box>()) t += $"\n  game chest at {place(b.transform.position)} object {(b.Property == null ? -1 : b.Property.ObjectId)} open {b.isOpen}";
            foreach (var m in UObject.FindObjectsOfType<Moving>()) t += $"\n  game moving tiles at {place(m.transform.position)} raw {m.transform.position} object {(m.Property == null ? -1 : m.Property.ObjectId)} playing {m.IsPlaying} frame {m.GetElapsedFrame()} key '{m.GetCurrentAnimKey()}'";
            return t;
        }
    }
}
