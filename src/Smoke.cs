using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace FF6TwoDHD
{
    /// <summary>
    /// Where the game's own smoke and steam belongs on a rebuilt map. In the flat game a puff floats on the top layer, right over a drawn chimney. The 3D chimney
    /// has a real height and stands somewhere else, so a small table says which puff goes where. A line with - hides what the game draws there: a puff, or a thing such as a boulder that the 3D place has itself. A line with = is for a thing on the same layer that does not shine, such as an animal. Written by target/town_smoke.py.
    /// </summary>
    public sealed class Smoke
    {
        readonly List<(float x, float y, bool shown, Vector3 to)> puffs = new List<(float, float, bool, Vector3)>();
        readonly List<(float x, float y, char sign)> signs = new List<(float, float, char)>();
        public int Count => puffs.Count;

        /// <summary>Null when the map has no table: then smoke rises from the ground where the game has it.</summary>
        public static Smoke Load(string file)
        {
            if (!File.Exists(file)) return null;
            var s = new Smoke(); var c = CultureInfo.InvariantCulture;
            foreach (var line in File.ReadAllLines(file))
            {
                var a = line.Split('#')[0].Split(' ', StringSplitOptions.RemoveEmptyEntries); if (a.Length < 3) continue;
                if (a[2] == "-" || a[2] == "=") s.signs.Add((float.Parse(a[0], c), float.Parse(a[1], c), a[2][0])); if (a[2] == "=") continue;
                bool shown = a[2] != "-"; if (shown && a.Length < 5) throw new InvalidDataException(file + ": " + line);
                s.puffs.Add((float.Parse(a[0], c), float.Parse(a[1], c), shown, shown ? new Vector3(float.Parse(a[2], c), float.Parse(a[3], c), float.Parse(a[4], c)) : Vector3.zero));
            }
            return s;
        }

        /// <summary>What the table says about a thing at this place of the original map: - the 3D place has it, = it does not shine, a space: nothing.</summary>
        public char At(float x, float y) { foreach (var s in signs) if (MathF.Abs(s.x - x) + MathF.Abs(s.y - y) < 10f) return s.sign; return ' '; }

        /// <summary>Looks up a puff by its place on the original map. False: the table does not know it.</summary>
        public bool Find(float x, float y, out bool shown, out Vector3 to)
        {
            float best = 10f; shown = false; to = Vector3.zero; bool found = false;
            foreach (var p in puffs) { float d = MathF.Abs(p.x - x) + MathF.Abs(p.y - y); if (d < best) { best = d; shown = p.shown; to = p.to; found = true; } }
            return found;
        }
    }
}
