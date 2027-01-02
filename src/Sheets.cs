using System;
using System.Collections.Generic;
using UnityEngine;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>
    /// Over some maps the game lays a flat sheet, as large as its own picture, with clouds or the shadows of clouds that drift across. A camera that looks down at an angle
    /// sees where such a sheet ends. The 3D places have clouds and shadows of their own (see world.hlsl), so the sheets stay out of their picture. They come back right after it, for the flat picture and the small map.
    /// </summary>
    sealed class Sheets
    {
        const string Shaders = "Unlit/Foreground"; readonly List<MeshRenderer> all = new List<MeshRenderer>(); float next; int looks; bool hidden;

        /// <summary>A new map: it may have other sheets, and they may come a moment later than the map itself.</summary>
        public void Forget() { Show(); all.Clear(); looks = 0; next = 0f; }

        public void Hide()
        {
            float now = Time.unscaledTime; if (now >= next) { next = now + (looks++ < 4 ? .3f : 10f); Search(); }
            foreach (var r in all) if (r != null) r.forceRenderingOff = true; hidden = all.Count > 0;
        }

        public void Show() { if (!hidden) return; hidden = false; foreach (var r in all) if (r != null) r.forceRenderingOff = false; }

        void Search()
        {
            long from = Cost.Start(); all.Clear();
            foreach (var r in UObject.FindObjectsOfType<MeshRenderer>()) { if (r == null) continue; var m = r.sharedMaterial; if (m != null && m.shader != null && m.shader.name.StartsWith(Shaders, StringComparison.Ordinal)) all.Add(r); }
            Cost.Stop("looking for sheets of clouds", from);
        }
    }
}
