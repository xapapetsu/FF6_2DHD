using System;
using HarmonyLib;
using UnityEngine;
using Front = Last.Camera.FrontRenderTarget;
using Shots = Last.Map.MapScreenShotProcedure;

namespace FF6TwoDHD
{
    /// <summary>
    /// The game saves by itself about a second after every change of map, and packs a small picture of the scene into the save. Flat, that picture has 320x180 points. With
    /// 2D-HD the scene is drawn 36 times as large, and packing it stopped the game for almost half a second. So the picture is made small first.
    /// </summary>
    static class SavePicture
    {
        const int Wide = 480, Tall = 270; static RenderTexture half, small; static bool failed; static int said; static long from;

        public static void Start()
        {
            try { Harmony.CreateAndPatchAll(typeof(SavePicture), "ff6.twodhd.savepicture"); }
            catch (Exception e) { Plugin.L.LogError("the pictures in the saves stay large: " + e); }
        }

        [HarmonyPatch(typeof(Front), nameof(Front.CreateSaveScreenShot)), HarmonyPostfix]
        static void Made(ref Texture2D __result)
        {
            if (failed || __result == null || __result.width <= 640) return;
            try
            {
                long start = Cost.Start(); var big = __result; if (half == null) half = new RenderTexture(Wide * 2, Tall * 2, 0); if (small == null) small = new RenderTexture(Wide, Tall, 0);
                var was = RenderTexture.active; Graphics.Blit(big, half); Graphics.Blit(half, small); RenderTexture.active = small;
                var t = new Texture2D(Wide, Tall, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, Wide, Tall), 0, 0, false); t.Apply(); RenderTexture.active = was;
                if (said++ < 2) Plugin.L.LogInfo($"Picture for the save made small: {big.width}x{big.height} -> {Wide}x{Tall}."); __result = t; UnityEngine.Object.Destroy(big); Cost.Stop("picture for the save", start);
            }
            catch (Exception e) { failed = true; Plugin.L.LogError("picture for the save: " + e); }
        }

        [HarmonyPatch(typeof(Shots), nameof(Shots.TextureToString)), HarmonyPrefix]
        static void Packs() => from = Cost.Start();
        [HarmonyPatch(typeof(Shots), nameof(Shots.TextureToString)), HarmonyPostfix]
        static void Packed() => Cost.Stop("the game packs the picture", from);
    }
}
