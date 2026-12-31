using System;
using System.Collections.Generic;
using HarmonyLib;
using UnityEngine;
using Last.UI;
using Last.UI.KeyInput;
using Menu = Last.UI.KeyInput.ConfigActualDetailsControllerBase;
using FF6Menu = Serial.FF6.UI.KeyInput.ConfigActualDetailsController;

namespace FF6TwoDHD
{
    /// <summary>The game's own setting "Graphic Display" (Configuration in the main menu) has the values Standard and Classic. This adds 2D-HD as the third.
    /// The game keeps its value in the save files, so it never learns of a third one: for the game 2D-HD is Standard, and the mod's own settings remember the choice.</summary>
    static class Choice
    {
        const int Hd = 2; const string Name = "2D-HD";
        /// <summary>Set when the player chooses in the menu: true for 2D-HD.</summary>
        public static Action<bool> Chosen; static bool on, failed, resting; static readonly List<ConfigCommandController> lines = new List<ConfigCommandController>(); static float nextLook, nextGlass; static Material glass;

        public static void Start(bool hd, Action<bool> chosen)
        {
            on = hd; Chosen = chosen;
            try { Harmony.CreateAndPatchAll(typeof(Choice), "ff6.twodhd.choice"); }
            catch (Exception e) { Plugin.L.LogError("the setting Graphic Display stays without 2D-HD (F6 works): " + e); }
        }

        static bool Mine(ConfigCommandController c) => c != null && c.commandsData != null && c.commandsData.configCommandType == ConfigCommandType.AnalogMode;

        /// <summary>Keeps the line in step with F6, and shows 2D-HD where the game would show the Standard it knows about.</summary>
        public static void Tick(bool hd)
        {
            on = hd; if (failed || Time.unscaledTime < nextLook) return; nextLook = Time.unscaledTime + 0.1f;
            try { for (int i = lines.Count - 1; i >= 0; i--) if (lines[i] == null) lines.RemoveAt(i); else if (lines[i].gameObject.activeInHierarchy) Show(lines[i]); }
            catch (Exception e) { Failed(e); }
        }
        public static void Failed(Exception e) { failed = true; Plugin.L.LogError("Graphic Display: " + e); }
        /// <summary>What the game itself has in its settings: 0 Standard, 1 Classic.</summary>
        static int Stored() => Last.Management.UserDataManager.Instance()?.Config?.AnalogModeIndex ?? 0;

        /// <summary>Classic is a switch on the last picture the game draws. It can still be on with 2D-HD: after F6, or when a save was made with Classic. Then it rests until 2D-HD is off again.
        /// Called right before that picture is drawn, because the game switches it on again whenever another of its settings changes.</summary>
        public static void Glass(Camera cam)
        {
            if (failed || !on && !resting || cam.name != "CameraFrontFilter") return;
            if (glass == null) { if (Time.unscaledTime < nextGlass) return; nextGlass = Time.unscaledTime + 1f; foreach (var v in UnityEngine.Object.FindObjectsOfType<Canvas>()) if (v.worldCamera != null && v.worldCamera.name == cam.name) foreach (var g in v.GetComponentsInChildren<UnityEngine.UI.Image>(true)) if (g.material != null && g.material.shader.name == "Last/PostProcessLite") glass = g.material; if (glass == null) return; }
            if (on) { if (glass.IsKeywordEnabled("FAKE_CRT")) { glass.DisableKeyword("FAKE_CRT"); if (!resting) Plugin.L.LogInfo("Classic rests while 2D-HD is on."); resting = true; } }
            else { resting = false; if (Stored() == 1) { glass.EnableKeyword("FAKE_CRT"); Plugin.L.LogInfo("Classic is back."); } }
        }
        static void Show(ConfigCommandController c)
        {
            var names = c.nameList; if (names == null || names.Count < 2) return; if (names.Count == Hd) names.Add(Name);
            int want = on ? Hd : c.targetIndex == Hd ? Mathf.Clamp(Stored(), 0, 1) : c.targetIndex; if (want != c.targetIndex) c.SetTargetIndex(want); if (c.GetArrowChangeText()?.text != names[want]) c.SetArrowChangeText(names[want]);
        }

        [HarmonyPatch(typeof(FF6Menu), nameof(FF6Menu.SetCommandNameList)), HarmonyPostfix]
        static void Names(ConfigCommandController __0) { try { if (Mine(__0)) { if (!lines.Exists(l => l != null && l.GetInstanceID() == __0.GetInstanceID())) lines.Add(__0); Show(__0); } } catch (Exception e) { Plugin.L.LogError("Graphic Display: " + e); } }

        [HarmonyPatch(typeof(Menu), nameof(Menu.SetAnalogMode)), HarmonyPrefix]
        static void Value(ref int __0)
        {
            bool hd = __0 == Hd; Plugin.L.LogInfo("Graphic Display: " + (hd ? Name : __0 == 1 ? "Classic" : "Standard") + " chosen."); if (hd) __0 = 0; on = hd;
            try { Chosen?.Invoke(hd); } catch (Exception e) { Plugin.L.LogError("Graphic Display: " + e); }
        }
    }
}
