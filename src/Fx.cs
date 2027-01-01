using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace FF6TwoDHD
{
    /// <summary>Blur, haze, glow and mood on the finished map picture, through the add-on in native/. Menus and text are drawn later, so they stay sharp.</summary>
    unsafe class Fx
    {
        readonly delegate* unmanaged<void*> getEvent; readonly delegate* unmanaged<void*, int, int, float*, void> set; readonly delegate* unmanaged<byte*, int, int*, int*, float*, void> status;
        readonly delegate* unmanaged<int, char*, float*, int> worldLoad; readonly delegate* unmanaged<int, void> worldUnload; readonly delegate* unmanaged<int, void*, int, int, float*, float*, float*, float, float, int, float*, void> worldSet; readonly delegate* unmanaged<int, void> worldParts; readonly delegate* unmanaged<float, void> worldPrints; readonly delegate* unmanaged<float*, void> worldPrintTime; readonly delegate* unmanaged<int, float*, void> worldMove; readonly delegate* unmanaged<float*, void> worldMood; readonly delegate* unmanaged<float*, int, void> worldSmoke, worldSave; readonly delegate* unmanaged<int> worldBusy; readonly delegate* unmanaged<float*, void> worldStep;
        readonly CommandBuffer[] before = { new CommandBuffer { name = "FF6TwoDHD world" }, new CommandBuffer { name = "FF6TwoDHD fight" } }; readonly UnityEngine.Camera[] hooked = new UnityEngine.Camera[2]; readonly int[] slots = new int[2]; readonly bool[] begun = new bool[2]; int slot;      // place 0 is the map, place 1 the fight
        readonly IntPtr callback; CommandBuffer buffer; bool useBuffer, broken; IntPtr picture; int pictureId, pictureW;
        public bool On = true; public int Asked;

        public Fx(string file)
        {
            if (SystemInfo.graphicsDeviceType != GraphicsDeviceType.Direct3D11) throw new Exception("the game is using " + SystemInfo.graphicsDeviceType + ", not Direct3D 11");
            var lib = NativeLibrary.Load(file);
            getEvent = (delegate* unmanaged<void*>)NativeLibrary.GetExport(lib, "FxEvent"); set = (delegate* unmanaged<void*, int, int, float*, void>)NativeLibrary.GetExport(lib, "FxSet");
            status = (delegate* unmanaged<byte*, int, int*, int*, float*, void>)NativeLibrary.GetExport(lib, "FxStatus"); callback = (IntPtr)getEvent();
            worldLoad = (delegate* unmanaged<int, char*, float*, int>)NativeLibrary.GetExport(lib, "WorldLoadAt"); worldUnload = (delegate* unmanaged<int, void>)NativeLibrary.GetExport(lib, "WorldUnloadAt");
            worldSet = (delegate* unmanaged<int, void*, int, int, float*, float*, float*, float, float, int, float*, void>)NativeLibrary.GetExport(lib, "WorldSet"); worldParts = (delegate* unmanaged<int, void>)NativeLibrary.GetExport(lib, "WorldParts"); worldPrints = (delegate* unmanaged<float, void>)NativeLibrary.GetExport(lib, "WorldPrints"); worldPrintTime = (delegate* unmanaged<float*, void>)NativeLibrary.GetExport(lib, "WorldPrintTime"); worldMove = (delegate* unmanaged<int, float*, void>)NativeLibrary.GetExport(lib, "WorldMove"); worldMood = (delegate* unmanaged<float*, void>)NativeLibrary.GetExport(lib, "WorldMood"); worldSmoke = (delegate* unmanaged<float*, int, void>)NativeLibrary.GetExport(lib, "WorldSmoke"); worldSave = (delegate* unmanaged<float*, int, void>)NativeLibrary.GetExport(lib, "WorldSave"); worldBusy = (delegate* unmanaged<int>)NativeLibrary.GetExport(lib, "WorldBusy"); worldStep = (delegate* unmanaged<float*, void>)NativeLibrary.GetExport(lib, "WorldStep");
        }

        /// <summary>Call while the map camera's picture is still the one being drawn to.</summary>
        public void Draw(RenderTexture rt, float near, float far, float focus)
        {
            if (!On || broken || rt == null) return;
            if (pictureId != rt.GetInstanceID() || pictureW != rt.width) { picture = rt.GetNativeTexturePtr(); pictureId = rt.GetInstanceID(); pictureW = rt.width; }   // slow call, so only when the picture changes
            var haze = Read(Plugin.HazeColour.Value, new Color(.16f, .22f, .36f)); var tint = Read(Plugin.Tint.Value, Color.white);
            float* p = stackalloc float[24] { near, far, focus, Plugin.Sharp.Value, Mathf.Max(1f, Plugin.BlurRange.Value), Plugin.Blur.Value * rt.height / 1080f, Mathf.Max(1f, Plugin.HazeLength.Value), Plugin.Haze.Value,
                haze.r, haze.g, haze.b, 0, Plugin.Glow.Value, Plugin.GlowFrom.Value, Plugin.Vignette.Value, Plugin.Brightness.Value, tint.r, tint.g, tint.b, 0, 0, 0, 0, 0 };
            set((void*)picture, rt.width, rt.height, p);
            if (!useBuffer)
            {
                try { GL.IssuePluginEvent(callback, 1); GL.InvalidateState(); Asked++; return; }
                catch (Exception e) { useBuffer = true; Plugin.L.LogInfo("Direct call not available (" + e.Message + "), using a command buffer."); }
            }
            try { if (buffer == null) { buffer = new CommandBuffer(); buffer.IssuePluginEvent(callback, 1); } Graphics.ExecuteCommandBuffer(buffer); Asked++; }
            catch (Exception e) { broken = true; Plugin.L.LogError("picture effects unavailable: " + e); }
        }

        void Hand(RenderTexture rt) { if (pictureId != rt.GetInstanceID() || pictureW != rt.width) { picture = rt.GetNativeTexturePtr(); pictureId = rt.GetInstanceID(); pictureW = rt.width; } }

        /// <summary>What the footprints have cost the processor since the last time somebody asked, for the report.</summary>
        public string PrintTime() { var v = stackalloc float[4]; worldPrintTime(v); return string.Format(System.Globalization.CultureInfo.InvariantCulture, "footprints: {0:F0} pictures, {1:F3} ms each, {2:F2} ms at most, {3:F0} of them now", v[0], v[1] / System.Math.Max(1f, v[0]), v[2], v[3]); }
        /// <summary>Reads a rebuilt map. Safe to call away from the main thread, because nothing in it touches Unity.</summary>
        /// <summary>place: 0 = the map, 1 = the battlefield. light: 0 = as it was built, 1 = by day, 2 = on a dull and foggy day, 3 = deep under the sand, see Story.</summary>
        public int LoadWorld(string file, float[] head, int place = 0, int light = 0) { worldPrints(Plugin.PrintSeconds.Value); fixed (char* f = file + "\0") fixed (float* h = head) return worldLoad(place + light * 2, f, h); }
        public void DropWorld(int place = 0) { StopWorld(place); worldUnload(place); }
        /// <summary>Which movable parts of the map stay unseen: one bit for each part, 1 to 7.</summary>
        public void SetParts(int hide) => worldParts(hide);
        /// <summary>Turns and slides parts. Twelve numbers for each: a point on the axis, the number of the part plus a thousandth of how far from the axis it reaches (0: all of the part), the axis and the angle in radians, how far it slides, and 1 if its shadow may stay where it is.</summary>
        public void Move(float[] v, int count) { fixed (float* p = v) for (int i = 0; i < count && i * 12 + 12 <= v.Length; i++) worldMove(i, p + i * 12); }
        /// <summary>Only one of the sixteen places, with twelve numbers that begin at from.</summary>
        public void Move(int slot, float[] v, int from) { if (from + 12 <= v.Length) fixed (float* p = v) worldMove(slot, p + from); }
        /// <summary>How much of the map still has to be handed to the graphics card or be given its shadows. The scene stays black until this is 0.</summary>
        public int Busy() => worldBusy();
        /// <summary>The foot of a walking machine comes down on the snow and leaves its print. It points north. wide: in units; side: 1 left, -1 right.</summary>
        public void Step(float x, float y, float z, float wide, float side) { float* v = stackalloc float[7]; v[0] = x; v[1] = y; v[2] = z; v[3] = 0f; v[4] = 1f; v[5] = wide / 6.7f; v[6] = side; worldStep(v); }
        /// <summary>Where the game's smoke leaves the chimneys, up to sixteen of them. Four numbers for each: the place and how far it reaches.</summary>
        /// <summary>Save points: x, y, z and the radius of the circle of light on the floor, two at most.</summary>
        public void Save(float[] v, int n) { fixed (float* p = v) worldSave(p, n); }
        public void Smoke(float[] v, int n) { fixed (float* p = v) worldSmoke(p, n); }
        /// <summary>The look of a memory: how far the picture sways, how many waves, where they are, how brown; how much colour stays, how blurred, how dark towards the edges, how strong all of it is (0 = off).</summary>
        public void Mood(float[] v) { if (v.Length < 8) return; fixed (float* p = v) worldMood(p); }

        /// <summary>Call just before the map camera draws. The cave is drawn first, then the game adds its people on top.</summary>
        public void BeginWorld(UnityEngine.Camera cam, Matrix4x4 toPicture, Vector3 eye, float focus, float[] people, int count, int place = 0)
        {
            var rt = cam.targetTexture; if (broken || rt == null) return; Hand(rt); slots[place] = slot = (slot + 1) & 7; var back = toPicture.inverse;
            float* a = stackalloc float[16], b = stackalloc float[16], e = stackalloc float[3] { eye.x, eye.y, eye.z }; for (int i = 0; i < 16; i++) { a[i] = toPicture[i]; b[i] = back[i]; }
            fixed (float* p = people) worldSet(slot, (void*)picture, rt.width, rt.height, a, b, e, Time.unscaledTime % 3600f, focus, count, p);
            before[place].Clear(); before[place].IssuePluginEvent(callback, 2 + place * 2 + slot * 256);
            if (hooked[place] != cam) { StopWorld(place); cam.AddCommandBuffer(CameraEvent.BeforeForwardOpaque, before[place]); hooked[place] = cam; }
            begun[place] = true;
        }
        /// <summary>Call just before the map camera draws a story scene with a painted picture. The 3D place is finished at once, and after that nothing of it hides what the game draws.</summary>
        public void DrawBehind(UnityEngine.Camera cam, Matrix4x4 toPicture, Vector3 eye, float focus, float[] people, int count)
        {
            BeginWorld(cam, toPicture, eye, focus, people, count); if (!begun[0]) return; begun[0] = false;
            before[0].IssuePluginEvent(callback, 3 + slots[0] * 256); before[0].ClearRenderTarget(true, false, Color.clear); Asked++;
        }
        /// <summary>Call when the map camera has drawn everything.</summary>
        public void EndWorld(int place = 0) { if (!begun[place]) return; begun[place] = false; GL.IssuePluginEvent(callback, 3 + place * 2 + slots[place] * 256); GL.InvalidateState(); Asked++; }
        public void StopWorld(int place = 0) { if (hooked[place] != null) hooked[place].RemoveCommandBuffer(CameraEvent.BeforeForwardOpaque, before[place]); hooked[place] = null; begun[place] = false; }

        public void Forget() { pictureId = 0; }

        static Color Read(string s, Color other)
        {
            var q = s.Split(','); var c = System.Globalization.CultureInfo.InvariantCulture; var n = System.Globalization.NumberStyles.Float;
            return q.Length == 3 && float.TryParse(q[0], n, c, out var r) && float.TryParse(q[1], n, c, out var g) && float.TryParse(q[2], n, c, out var b) ? new Color(r, g, b) : other;
        }

        public string Status()
        {
            byte* t = stackalloc byte[512]; int runs, skips; float ms; status(t, 512, &runs, &skips, &ms); int n = 0; while (n < 511 && t[n] != 0) n++;
            return $"asked {Asked}, ran {runs}, skipped {skips}, {ms:F2} ms on the graphics card; {Encoding.ASCII.GetString(t, n)}";
        }
    }
}
