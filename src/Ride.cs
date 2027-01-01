using System;
using System.Globalization;
using Last.Map;
using UnityEngine;

namespace FF6TwoDHD
{
    /// <summary>
    /// A ride through a land without end. The game keeps everybody in the same place, lets them walk on the spot and slides one flat picture of sand along under them.
    /// Here they really ride: the 3D land comes towards them as fast as the game slides its sand, times the gait, and picks up speed and slows down instead of stopping dead.
    /// The land repeats after a few thousand units, which the add-on takes care of. maps.txt: "| ride 2.3 8192" means 2.3 times as fast on birds, and the land repeats after 8192.
    /// Seen from above the riders may be close together; from behind and low down they would hide each other. So they are drawn further apart, and nobody comes so near to the camera that the picture cuts them off.
    /// </summary>
    sealed class Ride
    {
        const float Middle = 15f * 16f + 8f, Front = 14.5f * 16f, Apart = 45f, Nearest = 66f, Aside = .5f, Far = 65536f;      // the row of the map in the middle of the riders, and where that row is drawn; how much further apart; how far south at most; how far to the right whoever is further back, or the bird in front would hide them; when to start counting again
        readonly float gait, round; int frame = -1; float pace = -1f, centre, seen; bool looked, broken; float birds = -9f, drift;

        Ride(float gait, float round) { this.gait = gait; this.round = round; }
        public float At { get; private set; }

        public static Ride For(string folder, int mapId)
        {
            var parts = Terrain.LineFor(folder, mapId); if (parts == null) return null;
            for (int r = 1; r < parts.Length; r++)
            {
                var w = parts[r].Split((char[])null, StringSplitOptions.RemoveEmptyEntries); if (w.Length == 0 || w[0] != "ride") continue;
                if (w.Length != 3) throw new FormatException("'ride' needs how much faster it goes on birds, and after how many units the land repeats"); return new Ride(float.Parse(w[1], CultureInfo.InvariantCulture), float.Parse(w[2], CultureInfo.InvariantCulture));
            }
            return null;
        }

        /// <summary>Birds run; machines and people on foot march.</summary>
        public void Bird() => birds = Time.unscaledTime;

        /// <summary>Call once a picture. camera: where the game's own camera looks on the original map, from left to right.</summary>
        public void Go(FieldController field, float camera)
        {
            if (frame == Time.frameCount) return; frame = Time.frameCount;
            if (!looked || Mathf.Abs(camera - seen) > 20f) { looked = true; centre = camera; } seen = camera;      // the camera is put somewhere at the start of a scene; when it only moves along, the riders keep their places
            float slide = 0f; if (!broken) try { var all = field != null && field.mainViewMapRenderer != null ? field.mainViewMapRenderer.layerOffsets : null; if (all != null && all.Length > 0 && all[0] != null) slide = all[0].scrollXPerSec; } catch (Exception e) { broken = true; Plugin.L.LogError("ride: " + e.Message); }
            float goal = Mathf.Abs(slide) * (Time.unscaledTime - birds < 1f ? gait : 1f), time = Mathf.Min(Time.deltaTime, 0.05f);
            if (pace < 0f || pace == 0f && At == 0f) pace = goal; else pace = Mathf.SmoothDamp(pace, goal, ref drift, goal < pace ? 0.16f : 0.30f, 9999f, Mathf.Max(time, 0.0001f));      // at the start the picture is still black
            if (goal == 0f && pace < 0.5f) pace = drift = 0f; At += pace * time; if (At > Far) At -= Far;
        }

        /// <summary>
        /// Here one sees as far as the horizon, and the game parks people outside its own picture, which is 270 high. north: how far somebody's feet are above the middle of it.
        /// Hidden is only who cannot be seen in the original either: feet above the upper edge, or the head of the tallest below the lower edge.
        /// </summary>
        public bool Beyond(float north) => north > 135f || north < -135f - 48f;

        /// <summary>How far from the game's own place somebody is drawn. x and y: on the original map, without the way they have come.</summary>
        public Vector2 Spread(float x, float y)
        {
            float a = x - centre, b = Middle - y, north = b >= 0f ? b + Apart * (1f - MathF.Exp(-b / Apart)) : Nearest * (MathF.Exp(b * 2f / Nearest) - 1f), east = a * .85f + Mathf.Sign(a) * Apart * (1f - MathF.Exp(-Mathf.Abs(a) / Apart)) + (Time.unscaledTime - birds < 1f ? north * Aside : 0f);
            return new Vector2(centre + east - x, north - (Front - y));
        }
    }
}
