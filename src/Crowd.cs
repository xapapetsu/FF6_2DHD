using System;
using System.Collections.Generic;
using UnityEngine;
using Body = Last.Entity.Field.FieldEntity;
using Icon = Last.Entity.Field.FieldInteractiveIcon;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>
    /// Everybody and everything the game draws on its map, also those who are hidden or have no picture yet: the game shows them later without a word.
    /// Looking through all of the game's objects takes longer than a picture may last. So that is done when a map begins and then only rarely, and in between the family
    /// trees found that way are watched: the number of objects in them changes in the very picture in which the game brings on somebody new. What a drawing is gets found
    /// out once and is looked at again a few at a time. While a menu or a fight is open the game switches its people off; they stay known, or they would be missing for a moment afterwards.
    /// </summary>
    sealed class Crowd
    {
        const int EffectLayer = 17; const byte Nothing = 0, Drawing = 1, Puff = 2;
        sealed class Known { public SpriteRenderer Flat; public MeshRenderer Mesh; public Transform T, Root, Seat; public int Id; public byte Kind; public bool Shadow, Sign; }
        readonly Dictionary<int, Known> known = new Dictionary<int, Known>(); readonly List<Known> looked = new List<Known>(), fresh = new List<Known>(); readonly HashSet<int> taken = new HashSet<int>();
        readonly Dictionary<int, byte> shaders = new Dictionary<int, byte>();      // 1: people, 2: their shadows, 3: puffs of smoke, 0: anything else
        readonly List<Transform> trees = new List<Transform>(); int size, frame = -1, again, first; float nextAll, freshUntil; bool changed;

        /// <summary>Every drawing on the map: its place, whether it is a shadow, the one of the game's people or things it belongs to, and the drawing itself.</summary>
        public readonly List<(Transform t, bool shadow, Transform root, SpriteRenderer r)> All = new List<(Transform, bool, Transform, SpriteRenderer)>();
        /// <summary>Those of them that can be seen in this picture.</summary>
        public readonly List<(Transform t, bool shadow, Transform root, SpriteRenderer r)> There = new List<(Transform, bool, Transform, SpriteRenderer)>();
        /// <summary>The game's "!" and "...".</summary>
        public readonly HashSet<int> Signs = new HashSet<int>();
        /// <summary>Who rides: the rider's drawing, and the place in the game's family tree where the mount's own drawings hang.</summary>
        public readonly Dictionary<int, Transform> Riders = new Dictionary<int, Transform>();
        public readonly List<Transform> Puffs = new List<Transform>();

        public static bool Seen(SpriteRenderer r) => r != null && r.gameObject.activeInHierarchy && r.enabled && r.sprite != null;

        /// <summary>A new map: whoever was on the old one is gone.</summary>
        public void Forget() { known.Clear(); looked.Clear(); fresh.Clear(); trees.Clear(); All.Clear(); There.Clear(); Signs.Clear(); Riders.Clear(); Puffs.Clear(); size = -1; first = 4; nextAll = 0f; frame = -1; }

        /// <summary>Once a picture, before anything is drawn.</summary>
        public void Look()
        {
            if (frame == Time.frameCount) return; frame = Time.frameCount; float now = Time.unscaledTime;
            for (int i = trees.Count - 1; i >= 0; i--) if (trees[i] == null) { trees.RemoveAt(i); changed = true; }
            if (now >= nextAll) { long t = Cost.Start(); SearchAll(); nextAll = now + (trees.Count == 0 ? 0.25f : first-- > 0 ? 1f : 8f); Cost.Stop("search for new families", t); }
            int n = 0; foreach (var q in trees) n += q.hierarchyCount; if (n != size) { size = n; changed = true; }
            LookAgain(now); if (changed) { long t = Cost.Start(); Gather(now); Cost.Stop("people gathered", t); }
            There.Clear(); foreach (var one in All) if (Seen(one.r)) There.Add(one);
        }

        /// <summary>All of the game's objects, to learn in which family trees its people are.</summary>
        void SearchAll()
        {
            foreach (var r in UObject.FindObjectsOfType<SpriteRenderer>()) if (r != null) Tree(Meet(r.GetInstanceID(), r, null));
            foreach (var r in UObject.FindObjectsOfType<MeshRenderer>()) if (r != null) Tree(Meet(r.GetInstanceID(), null, r));
        }
        void Tree(Known k) { if (k.Kind == Nothing) return; var top = k.T.root; foreach (var q in trees) if (q == top) return; trees.Add(top); changed = true; }

        void Gather(float now)
        {
            changed = false; All.Clear(); Signs.Clear(); Riders.Clear(); Puffs.Clear(); looked.Clear(); taken.Clear();
            foreach (var top in trees)
            {
                foreach (var r in top.GetComponentsInChildren<SpriteRenderer>(true)) if (r != null) Enter(Meet(r.GetInstanceID(), r, null));
                foreach (var r in top.GetComponentsInChildren<MeshRenderer>(true)) if (r != null) Enter(Meet(r.GetInstanceID(), null, r));
            }
            if (known.Count > looked.Count * 2 + 400) { known.Clear(); foreach (var k in looked) known[k.Id] = k; }
        }

        void Enter(Known k)
        {
            if (!taken.Add(k.Id)) return; looked.Add(k); if (k.Kind == Nothing) return; if (k.Kind == Puff) { Puffs.Add(k.T); return; }
            All.Add((k.T, k.Shadow, k.Root, k.Flat)); if (k.Sign) Signs.Add(k.Id); if (k.Seat != null) Riders[k.Id] = k.Seat;
        }

        Known Meet(int id, SpriteRenderer flat, MeshRenderer mesh)
        {
            if (known.TryGetValue(id, out var k)) return k; k = new Known { Id = id, Flat = flat, Mesh = mesh, T = flat != null ? flat.transform : mesh.transform }; Judge(k); known[id] = k; fresh.Add(k); freshUntil = Time.unscaledTime + 1f; return k;
        }

        /// <summary>The game sometimes finishes a drawing only after it has put it on the map. The new ones are looked at again for a second, all others in turn.</summary>
        void LookAgain(float now)
        {
            if (fresh.Count > 0) { int m = Math.Min(24, fresh.Count); for (int i = 0; i < m && fresh.Count > 0; i++) { again = (again + 1) % fresh.Count; if (fresh[again].T == null) fresh.RemoveAt(again); else Again(fresh[again]); } if (now > freshUntil) fresh.Clear(); return; }
            for (int i = 0; i < 6 && looked.Count > 0; i++) { again = (again + 1) % looked.Count; Again(looked[again]); }
        }
        void Again(Known k) { if (k.T == null) { changed = true; return; } if (Judge(k)) changed = true; }

        /// <summary>What is this? True if that is something else than before.</summary>
        bool Judge(Known k)
        {
            byte kind = Nothing; bool shadow = false, sign = false; Transform root = null, seat = null; Renderer r = k.Flat != null ? k.Flat : k.Mesh; int l = r.gameObject.layer;
            if (k.Flat != null ? l == 0 || l == EffectLayer : l == EffectLayer)
            {
                var m = r.sharedMaterial; var s = m != null ? m.shader : null; byte look = 0; if (s != null) { int id = s.GetInstanceID(); if (!shaders.TryGetValue(id, out look)) { var n = s.name; shaders[id] = look = n == "Last/FieldEffectEntityShader" ? (byte)3 : !n.StartsWith("Last/Sprites/Field", StringComparison.Ordinal) ? (byte)0 : n.EndsWith("ShadowShader", StringComparison.Ordinal) ? (byte)2 : (byte)1; } }
                if (k.Flat == null) { if (look == 3) kind = Puff; }
                else if (s == null || look == 1 || look == 2)
                {
                    var body = Owner(k.T); if (s != null || body != null) { kind = Drawing; shadow = s == null ? k.T.gameObject.name.Contains("Shadow") : look == 2; seat = Seat(k.T); if (body != null) { root = body.transform; sign = body.TryCast<Icon>() != null; } }
                }
            }
            if (kind == k.Kind && shadow == k.Shadow && sign == k.Sign && root == k.Root && seat == k.Seat) return false; k.Kind = kind; k.Shadow = shadow; k.Sign = sign; k.Root = root; k.Seat = seat; return true;
        }

        /// <summary>Unity's own way up the family tree passes over whoever is switched off, and a sign over a chest is switched off until somebody comes near.</summary>
        static Body Owner(Transform t) { for (int n = 0; t != null && n < 12; t = t.parent, n++) { var b = t.GetComponent<Body>(); if (b != null) return b; } return null; }

        static Transform Seat(Transform t) { var u = t.parent; for (int n = 0; u != null && n < 4; u = u.parent, n++) if (u.gameObject.name.Contains("RideOnEntity")) return u.parent; return null; }

        public string Report()
        {
            var t = $"people: {trees.Count} families, {looked.Count} objects looked at, {All.Count} drawings, {There.Count} seen, {Signs.Count} signs, {Puffs.Count} puffs"; foreach (var q in trees) if (q != null) t += $"\n  family '{q.name}' of {q.hierarchyCount}, on {q.gameObject.activeInHierarchy}"; return t;
        }
    }
}
