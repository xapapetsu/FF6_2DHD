using System;
using System.Collections.Generic;
using UnityEngine;
using Last.Map;
using Body = Last.Entity.Field.FieldEntity;
using Move = Last.Entity.Field.FieldPlayerConstants.MoveState;
using UCamera = UnityEngine.Camera;

namespace FF6TwoDHD
{
    /// <summary>
    /// The world map. For it the game uses a camera of its own: it lays the flat picture of the land down somewhere far away, looks at it from the south, and takes everybody's drawing there too, turned and made larger.
    /// (It can also show this map straight from above like a town, but then nobody gets into a town any more.) So everything stays as the game has it, and only while that camera draws, the drawings go back to
    /// where a town would have them, and the camera looks at the 3D land. Riding, sailing and flying keep the game's own picture.
    /// </summary>
    class Overworld
    {
        struct Was { public Transform t; public Vector3 pos, scale; public Quaternion rot; }
        sealed class Chain { public Body Who; public Transform Parent, Turned; }
        readonly List<Was> laid = new List<Was>(); readonly Dictionary<int, Chain> chains = new Dictionary<int, Chain>(); readonly HashSet<int> done = new HashSet<int>(); readonly BirdPicture picture = new BirdPicture(); string last = ""; bool broken;
        /// <summary>The camera of the world map shows the 3D land now, or will as soon as it is read.</summary>
        public bool On { get; private set; }

        /// <summary>Once a picture. land: this map has a 3D land and 2D-HD is on. scale: how many times 320x180 the picture should be.</summary>
        public void Tick(FieldMap fm, bool land, int scale)
        {
            On = false; var fc = land && !broken && fm != null ? fm.fieldController : null; bool tilted = fc != null && fc.birdViewController != null && fc.MapViewType != ViewType.Normal; var p = tilted ? fc.player : null;
            if (p != null) On = fc.MapViewType == ViewType.FlatBird && (p.moveState == Move.Walk || p.moveState == Move.Dush) && !p.IsDuringTakeoffAndLanding;
            var now = p == null ? "" : $"{fc.MapViewType}, {p.moveState}, {fc.birdViewController.GetCurrentMode()}"; if (now != last) { last = now; if (now != "") Plugin.L.LogInfo($"World map: {now}, 3D {On}"); }
            picture.Sharpen(tilted ? scale : 0);
        }
        public void Failed(Exception e) { Plugin.L.LogError("world map: " + e); Lift(); broken = true; On = false; picture.Sharpen(0); }

        /// <summary>Puts every drawing that can be seen where the map would have it if it were drawn from above. field: the middle of the game's picture of the map.</summary>
        public void Lay(List<(Transform t, bool shadow, Transform root, SpriteRenderer r)> there, Vector3 field)
        {
            if (laid.Count > 0) return; done.Clear(); if (chains.Count > 600) chains.Clear();
            foreach (var (_, _, root, _) in there)
            {
                if (root == null || !done.Add(root.GetInstanceID())) continue; var c = Of(root); if (c.Parent == null) continue; var q = root.position;
                Keep(c.Parent); c.Parent.position = new Vector3(q.x - field.x, q.y - field.y, q.z); c.Parent.rotation = Quaternion.identity; c.Parent.localScale = Vector3.one;
                if (c.Turned != null) { Keep(c.Turned); c.Turned.localPosition = Vector3.zero; c.Turned.localRotation = Quaternion.identity; c.Turned.localScale = Vector3.one; }
            }
        }
        void Keep(Transform t) => laid.Add(new Was { t = t, pos = t.localPosition, rot = t.localRotation, scale = t.localScale });
        public void Lift() { for (int i = laid.Count - 1; i >= 0; i--) { var w = laid[i]; if (w.t != null) { w.t.localPosition = w.pos; w.t.localRotation = w.rot; w.t.localScale = w.scale; } } laid.Clear(); }

        Chain Of(Transform root)
        {
            int id = root.GetInstanceID(); if (chains.TryGetValue(id, out var c) && c.Who != null && c.Parent != null) return c; c = new Chain { Who = root.GetComponent<Body>() }; c.Parent = c.Who == null ? null : c.Who.visualParent; c.Turned = c.Parent == null ? null : Find(c.Parent, "BirdOffset", 4); chains[id] = c; return c;
        }
        static Transform Find(Transform t, string name, int deep) { for (int i = 0; i < t.childCount; i++) { var u = t.GetChild(i); if (u.gameObject.name == name) return u; if (deep > 0) { var v = Find(u, name, deep - 1); if (v != null) return v; } } return null; }

        /// <summary>For the report: how the drawing of somebody hangs in the game's family tree.</summary>
        public static void Report(System.Text.StringBuilder b, Transform t) { for (int n = 0; t != null && n < 9; t = t.parent, n++) b.AppendLine($"  hangs on '{t.gameObject.name}' own place {t.localPosition} turned {t.localRotation.eulerAngles} size {t.localScale}, in all {t.position} {t.rotation.eulerAngles} {t.lossyScale}"); }
    }

    /// <summary>The picture of the game's camera for the world map and for the march at the beginning. The game draws it in half the size of a modern screen.</summary>
    class BirdPicture
    {
        RenderTexture picture; UCamera eye; int wasW, wasH, wasDepth; float next;
        public string Size => picture == null ? "none" : picture.width + "x" + picture.height;
        /// <summary>When a fight is over the game works out anew how much of the picture to fill, from the small size it knows: of a larger picture that would be a corner.</summary>
        public static void Whole(UCamera c) { if (c.rect.width < .999f || c.rect.height < .999f) c.rect = new Rect(0f, 0f, 1f, 1f); }
        /// <summary>scale: how many times 320x180 it should be, 0 = as the game had it.</summary>
        public void Sharpen(int scale)
        {
            if (eye != null) Whole(eye); if (scale <= 0) { if (picture != null) { picture.Release(); picture.width = wasW; picture.height = wasH; picture.depth = wasDepth; picture.Create(); } picture = null; return; }
            if (picture != null && Time.unscaledTime < next) return; next = Time.unscaledTime + .25f; RenderTexture now = null; foreach (var c in UCamera.allCameras) if (c != null && c.name == March.Eye && c.targetTexture != null) { now = c.targetTexture; eye = c; Whole(c); } if (now == null || (picture != null && now.GetInstanceID() == picture.GetInstanceID())) return;
            picture = now; wasW = picture.width; wasH = picture.height; wasDepth = picture.depth; int w = Math.Max(wasW, 320 * scale); if (w == wasW && wasDepth >= 24) return;
            picture.Release(); picture.width = w; picture.height = w * wasH / wasW; picture.depth = 24; picture.Create(); Plugin.L.LogInfo($"Picture of the far view: {wasW}x{wasH} -> {picture.width}x{picture.height}, depth {wasDepth} -> {picture.depth}");
        }
    }
}
