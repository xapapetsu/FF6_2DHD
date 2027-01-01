using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

namespace FF6TwoDHD
{
    /// <summary>
    /// Some places are made to be looked at across a valley instead of from above. For them maps.txt says where the camera is, depending on how far down the map the
    /// game's own camera looks: "| view 5:8:150:240:0 24:24:112:240:130" means row:pitch:height:tall:north for as many rows as needed, and in between it glides.
    /// The pitch is how many degrees it looks down, the height is that of the point it looks at, tall is how much of the world fits into the picture there, and north
    /// moves that point away from the game's own.  "| until 1:0" ends that once this mark of the story is set: the place then has the usual camera. "| far 8" shows the world up to
    /// eight times as far as the camera is away from what it looks at, instead of four.  "| shy" keeps people out of sight until they walk: the game parks them just below the edge of its own picture.
    /// </summary>
    sealed class View
    {
        const int Values = 5;
        readonly List<float[]> keys = new List<float[]>(); readonly Dictionary<int, Vector2> stood = new Dictionary<int, Vector2>(); readonly Dictionary<int, int> steps = new Dictionary<int, int>();
        bool shy, over; int frame = -1; readonly HashSet<int> seen = new HashSet<int>();
        public bool Moves => keys.Count > 0;
        public float Pitch, Height, Tall, North, Far = 4f;

        /// <summary>Is this a word of maps.txt that this class understands? All others are about the light, see Story.</summary>
        public static bool Knows(string word) => word == "view" || word == "shy" || word == "until" || word == "far" || word == "only" || word == "ride" || word == "from";

        public static View For(string folder, int mapId)
        {
            var parts = Terrain.LineFor(folder, mapId); if (parts == null) return null; var v = new View();
            for (int r = 1; r < parts.Length; r++)
            {
                var words = parts[r].Split((char[])null, StringSplitOptions.RemoveEmptyEntries); if (words.Length == 0) continue; if (words[0] == "shy") v.shy = true;
                if (words[0] == "until") for (int i = 1; i < words.Length; i++) v.over |= Story.Has(words[i]); if (words[0] == "far") v.Far = float.Parse(words[1], CultureInfo.InvariantCulture); if (words[0] != "view") continue;
                for (int i = 1; i < words.Length; i++)
                {
                    var p = words[i].Split(':'); var k = new float[Values]; if (p.Length != Values) throw new FormatException($"'{words[i]}' is not row:pitch:height:tall:north");
                    for (int j = 0; j < Values; j++) k[j] = float.Parse(p[j], CultureInfo.InvariantCulture); if (v.keys.Count > 0 && k[0] <= v.keys[v.keys.Count - 1][0]) throw new FormatException("the rows of a view have to rise"); v.keys.Add(k);
                }
            }
            if (v.over) v.keys.Clear(); return v.shy || v.Moves ? v : null;
        }

        /// <summary>Where the camera is when the game's own looks at this row. The way between the given rows is smooth: no corner in it, and never beyond the values on both sides.</summary>
        public void Look(float row)
        {
            int n = keys.Count, i = 0; row = Mathf.Clamp(row, keys[0][0], keys[n - 1][0]); while (i < n - 2 && row > keys[i + 1][0]) i++;
            float At(int j) { if (n == 1) return keys[0][j]; float h = keys[i + 1][0] - keys[i][0], t = (row - keys[i][0]) / h, a = Slope(i, j) * h, b = Slope(i + 1, j) * h, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * keys[i][j] + (t3 - 2 * t2 + t) * a + (3 * t2 - 2 * t3) * keys[i + 1][j] + (t3 - t2) * b; }
            Pitch = At(1); Height = At(2); Tall = At(3); North = At(4);
        }

        float Slope(int i, int j)
        {
            float Between(int k) => (keys[k + 1][j] - keys[k][j]) / (keys[k + 1][0] - keys[k][0]); if (i == 0) return Between(0); if (i == keys.Count - 1) return Between(i - 1);
            float a = Between(i - 1), b = Between(i); return a * b <= 0f ? 0f : 2f * a * b / (a + b);
        }

        /// <summary>Is this person still waiting for their cue? A walk is made of small steps; being put somewhere else is one big one.</summary>
        public bool Waits(Transform who)
        {
            if (!shy || who == null) return false; int id = who.GetInstanceID(); if (steps.TryGetValue(id, out int s) && s > 2) return false;
            if (frame != Time.frameCount) { frame = Time.frameCount; seen.Clear(); } if (!seen.Add(id)) return true;
            var p = who.position; var at = new Vector2(p.x, p.y); if (!stood.TryGetValue(id, out var was)) { stood[id] = at; return true; }
            float far = (at - was).magnitude; stood[id] = at; if (far > 0.02f && far < 8f) steps[id] = s + 1; else if (far >= 8f) steps[id] = 0; return true;
        }
    }
}
