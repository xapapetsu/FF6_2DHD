using System;
using System.Collections.Generic;
using UnityEngine;

namespace FF6TwoDHD
{
    /// <summary>
    /// Movements that are no steps. The flat game has only two directions, so whoever hops is moved up the map and down again, as if they took a step north and back; in 3D
    /// that walks through walls. The game moves only their drawing for it and leaves them where they are, so here that distance is taken off the way and becomes real height. The other thing: a story scene may put somebody a few tiles further in one go, where the flat picture hides it. In 3D it can be seen, so
    /// they cover that short way in a moment instead.
    /// </summary>
    static class Steps
    {
        sealed class Hop { public float Rest, Now; public float Since; public int Frame; }
        sealed class Stand { public Vector2 At, Behind; public int Frame; }
        static readonly Dictionary<int, Hop> hops = new Dictionary<int, Hop>(); static readonly Dictionary<int, Stand> stands = new Dictionary<int, Stand>();
        public static Action<string> Tell;      // set while a film runs
        public static void Forget() { hops.Clear(); stands.Clear(); }

        /// <summary>Call once a picture for everybody who can be seen. above: how far up the map their drawing is from where the game has them. Whoever hops leaves their usual distance for a moment.</summary>
        public static void Lift(int who, float above)
        {
            float time = Time.unscaledTime; int frame = Time.frameCount; if (!hops.TryGetValue(who, out var h) || frame - h.Frame > 2) hops[who] = h = new Hop { Rest = above, Now = above, Since = time }; else if (h.Frame == frame) return; h.Frame = frame;
            if (Mathf.Abs(above - h.Now) > 0.01f) { h.Now = above; h.Since = time; } if (above < h.Rest || time - h.Since > 0.8f) h.Rest = above;
        }

        /// <summary>How high somebody is in the air right now, in the middle of a hop.</summary>
        public static float Up(int who) => hops.TryGetValue(who, out var h) && Time.frameCount - h.Frame <= 1 && h.Now - h.Rest > 0.3f ? h.Now - h.Rest : 0f;

        const float Shortest = 11f, Longest = 72f, Speed = 170f;
        /// <summary>Call once a picture for everybody who can be seen. at: where the game has them. Returns how far behind that they still are to be drawn.</summary>
        public static Vector2 Behind(int who, Vector2 at)
        {
            int frame = Time.frameCount; if (!stands.TryGetValue(who, out var s)) { stands[who] = new Stand { At = at, Frame = frame }; return default; } if (s.Frame == frame) return s.Behind;
            var step = at - s.At; float far = step.magnitude; bool here = frame - s.Frame == 1; s.At = at; s.Frame = frame;
            if (!here) s.Behind = default; else if (far > Shortest && far < Longest) s.Behind -= step; else if (far >= Longest) s.Behind = default;
            s.Behind = Vector2.MoveTowards(s.Behind, Vector2.zero, Speed * Mathf.Min(Time.unscaledDeltaTime, 0.05f)); return s.Behind;
        }
    }
}
