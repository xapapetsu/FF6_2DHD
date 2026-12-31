using System;
using System.Collections.Generic;
using HarmonyLib;
using UnityEngine;
using Effect = Last.Map.Filter.ScreenEffectSetting;
using Filters = Last.Map.Filter.FilterManager;

namespace FF6TwoDHD
{
    /// <summary>
    /// When a memory begins, the flat game lays a picture of its own over the map that sways and turns brown. With the 3D map that would be a jump back to the flat
    /// original. So the game's picture stays unseen as long as the 3D map is there, and the renderer lets the 3D picture sway and fade with the game's own numbers.
    /// </summary>
    static class Memory
    {
        sealed class Ramp { public string Name; public float From, To, Seconds, Time; public int Born; }
        static readonly Dictionary<string, float> now = new Dictionary<string, float>(); static readonly List<Ramp> ramps = new List<Ramp>(); static readonly float[] mood = new float[8]; static MeshRenderer hidden;
        static bool on, ready, failed, ours; static float strength, phase; static int said;

        public static void Start()
        {
            try { Harmony.CreateAndPatchAll(typeof(Memory), "ff6.twodhd.memory"); ready = true; }
            catch (Exception e) { Plugin.L.LogError("memories keep the flat game's picture: " + e); }
        }
        static void Say(string t) { if (said++ < 60) Plugin.L.LogInfo("Screen effect: " + t); }
        static float Get(string name) => now.TryGetValue(name, out float v) ? v : 0f;

        [HarmonyPatch(typeof(Filters), nameof(Filters.UseScreenEffectFilter)), HarmonyPostfix]
        static void Use(Filters __instance, Effect __0)
        {
            try
            {
                if (__0 == null) return; int frame = Time.frameCount; ramps.RemoveAll(r => r.Born != frame); now.Clear(); on = true;      // the game asks for the fades that belong to this effect just before it switches it on
                now["use_raster"] = __0.use_raster ? 1f : 0f; now["use_wave"] = __0.use_wave ? 1f : 0f; now["raster_time_scale"] = __0.raster_time_scale; now["frequency"] = __0.frequency; now["amplitude"] = __0.amplitude;
                now["sepia_ratio"] = __0.sepia_ratio; now["vignette_scale"] = __0.vignette_scale; now["blur_ratio"] = __0.blur_ratio; now["saturation_value"] = __0.apply_change_saturation ? __0.saturation_value : 1f;
                foreach (var r in ramps) now[r.Name] = r.From; var t = "on"; foreach (var v in now) t += $" {v.Key} {v.Value}"; Say(t); Hide(__instance);      // at once, or the flat map would be seen for one picture
            }
            catch (Exception e) { Failed(e); }
        }

        [HarmonyPatch(typeof(Filters), nameof(Filters.AddScreenEffectTask)), HarmonyPostfix]
        static void Task(string __0, float __1, float __2, float __3)
        {
            try { Say($"{__0} from {__1} to {__2} in {__3} s"); ramps.RemoveAll(r => r.Name == __0); ramps.Add(new Ramp { Name = __0, From = __1, To = __2, Seconds = __3, Born = Time.frameCount }); now[__0] = __1; }
            catch (Exception e) { Failed(e); }
        }

        [HarmonyPatch(typeof(Filters), nameof(Filters.StopScreenEffect)), HarmonyPostfix]
        static void Stop() { if (on) Say("off"); on = false; }

        static void Failed(Exception e) { failed = true; Show(); Plugin.L.LogError("memories: " + e); }
        /// <summary>The game's own picture of the map stays unseen. Called again right before the map is drawn, because the game may bring it on at any time.</summary>
        public static void Hide(Filters filters)
        {
            if (!ours || !on || failed) return;
            try { var m = filters?.screenEffectFilter?.meshRenderer; if (m != null && m.enabled) { m.enabled = false; hidden = m; } } catch (Exception e) { Failed(e); }
        }
        static void Show() { if (hidden != null) hidden.enabled = true; hidden = null; }

        /// <summary>Once a picture, before anything is drawn. own: the 3D map is there and is being shown.</summary>
        public static void Tick(Filters filters, Fx fx, bool own)
        {
            if (!ready || failed) return; ours = own;
            try
            {
                float step = Mathf.Min(Time.deltaTime, 0.05f); for (int i = ramps.Count - 1; i >= 0; i--) { var r = ramps[i]; r.Time += step; float k = r.Seconds <= 0f ? 1f : Mathf.Clamp01(r.Time / r.Seconds); now[r.Name] = Mathf.Lerp(r.From, r.To, k); if (k >= 1f) ramps.RemoveAt(i); }
                var entity = filters?.screenEffectFilter; bool there = on && entity != null && entity.gameObject.activeInHierarchy;
                if (own && there) { var m = entity.meshRenderer; if (m != null && m.enabled) { m.enabled = false; hidden = m; } } else Show();
                bool want = own && there; if (!want && strength <= 0f) return;
                strength = own ? Mathf.MoveTowards(strength, want ? 1f : 0f, step / 0.12f) : 0f; phase -= step * 6.2832f * Get("raster_time_scale"); float s = strength * strength * (3f - 2f * strength), brown = Mathf.Clamp01(Get("sepia_ratio")), swing = Get("use_raster") > 0f ? Get("amplitude") : 0f;      // measured on the flat game: 5 is half a hundredth of the width, a frequency of 10 gives six waves
                mood[0] = 0.00102f * swing * s; mood[1] = 0.63f * Get("frequency"); mood[2] = phase; mood[3] = brown * 0.85f * s; mood[4] = Mathf.Clamp01(Get("saturation_value")); mood[5] = Mathf.Clamp01(Get("blur_ratio")) * s; mood[6] = 0.06f * Mathf.Min(swing, 5f) * s; mood[7] = s; fx?.Mood(mood);
            }
            catch (Exception e) { Failed(e); }
        }

        public static string Report(Filters filters)
        {
            var e = filters?.screenEffectFilter; var t = $"screen effect {(on ? "on" : "off")} strength {strength:F2} object {(e == null ? "none" : e.gameObject.activeInHierarchy ? "active" : "inactive")}"; if (e == null) return t;
            t += $" picture {(e.renderTexture == null ? "none" : e.renderTexture.name + " " + e.renderTexture.width + "x" + e.renderTexture.height)} drawn {e.meshRenderer != null && e.meshRenderer.enabled} layer {e.gameObject.layer} colour {e.TargetColor}"; foreach (var v in now) t += $"\n  {v.Key} {v.Value}"; return t;
        }
    }
}
