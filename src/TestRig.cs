using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Il2CppInterop.Runtime.Attributes;
using UnityEngine;
using UCamera = UnityEngine.Camera;
using UObject = UnityEngine.Object;
using CommonCamera = Last.Camera.CommonCamera;
using FieldPlayer = Last.Entity.Field.FieldPlayer;
using FieldPlayerController = Last.Map.FieldPlayerController;

namespace FF6TwoDHD
{
    /// <summary>Test rig: leans the field camera back in perspective and stands one 3D block beside the player.</summary>
    public class TestRig : MonoBehaviour
    {
        public TestRig(IntPtr p) : base(p) { }

        struct Saved { public TransparencySortMode sort; public Vector3 axis; public int mask; public bool terrain; }
        struct Pose { public Transform t; public Vector3 pos, scale; public Quaternion rot; }

        readonly Dictionary<int, Saved> saved = new Dictionary<int, Saved>();
        UCamera.CameraCallback pre, post;
        FieldPlayer player;
        SpriteRenderer playerSprite;
        GameObject block;
        Vector3 blockWorld;
        UCamera fieldMain;
        const string MapPicture = "Field";
        readonly Dictionary<int, (RenderTexture rt, int w, int h)> enlarged = new Dictionary<int, (RenderTexture, int, int)>();
        Terrain terrain;
        Footprints prints;
        /// <summary>A map drawn by our own renderer, with real lamps.</summary>
        class World { public float W, H, Ox, Oy, Pitch, Fov, Tall; public System.Threading.Tasks.Task<int> Loading; public float[] Head = new float[7]; public bool Ready, Moved, TryUpper; public float Sx, Sy, GameW, GameH; public Heights Land; public Smoke Smoke; public Parts Parts; public View View; public Castle Castle; public Ride Ride; public float Base; }
        World world; readonly float[] people = new float[32 * 8]; readonly List<(float far, SpriteRenderer r)> nearby = new List<(float, SpriteRenderer)>(); readonly List<SpriteRenderer> faces = new List<SpriteRenderer>();
        bool Rebuilt => terrain != null || (world != null && world.Ready);
        readonly Battle battle = new Battle(); March march; bool marched; Stage stage; readonly List<MeshRenderer> paintings = new List<MeshRenderer>();       // stage: the 3D place behind a painted story scene
        Fx fx; bool fxTried; float fxNear, fxFar, fxFocus, fxLog, frames, framesFrom;
        float lift, liftNorth, liftTime; int liftFrame = -1; bool liftSet; Vector2 liftAt;   // how high the camera is, following the ground under the player
        int mapId = -1; bool painted, sheetBroken; Transform sheet; UnityEngine.Rendering.CommandBuffer sheetDraw; const int SheetLayer = 23;       // painted: a story scene with one painted picture instead of a map; sheet: what the game colours the whole picture with
        float nextSprites, nextLook, veil, askedAt; Material black; FieldMap fieldMap;       // veil: while a 3D map is being read the scene stays black instead of showing the flat original, then it opens up
        readonly Crowd crowd = new Crowd(); readonly Sheets clouds = new Sheets(); int lookFrame, setups; (int, Vector3, float, string) setup; (float up, float north) heldHeight; Transform leadRoot; Vector3 leadAt; float leadUp; Vector2 heldAt; float heldTime = -9f; bool leadMine, leadHeld, dark; Vector2 calmAt, fellAt; float calmFocus, fellMiddle, fellTime = -9f; bool calm; readonly Dictionary<int, (float x, float middle)> fallers = new Dictionary<int, (float, float)>();
        readonly List<Pose> posed = new List<Pose>();
        readonly List<(Transform t, Vector3 p, bool shadow, Transform root, SpriteRenderer r)> placing = new List<(Transform, Vector3, bool, Transform, SpriteRenderer)>();
        readonly HashSet<int> ids = new HashSet<int>();
        readonly List<GameObject> raised = new List<GameObject>(); readonly HashSet<int> gone = new HashSet<int>(), shining = new HashSet<int>(), plain = new HashSet<int>(); readonly Dictionary<int, int> stars = new Dictionary<int, int>(); readonly Dictionary<int, (RenderTexture rt, int w, int h, FilterMode f)> soft = new Dictionary<int, (RenderTexture, int, int, FilterMode)>();
        const int GameMapLayer = 8, UpperMapLayer = 24, CeilingLayer = 25, EffectLayer = 17, PuffPictureLayer = 14;
        const float Tile = 16f;        // the game draws one unit per original pixel
        const float GroundZ = 250f;    // depth of the ground layer
        const float UpperZ = 200f;     // people on the game's upper level (bridges) are drawn at about 149, on the ground at 249
        const float Flatten = 0.01f;   // the game's layers sit 100 units apart; squash that gap but keep their order
        bool tilt, hooked, legacyInput = true, reported, announced;
        int preCalls; bool coarse, staged;
        float nextSearch, foundAt, nextErrorLog, nextField, nextPainted, nextSoft;

        void Start()
        {
            try
            {
                pre = (UCamera.CameraCallback)new Action<UCamera>(OnPre);
                post = (UCamera.CameraCallback)new Action<UCamera>(OnPost);
                UCamera.onPreCull = pre;
                UCamera.onPostRender = post;
                hooked = true;
            }
            catch (Exception e) { Plugin.L.LogWarning("Camera hooks unavailable: " + e.Message); }
            tilt = Plugin.TwoDHD.Value; Choice.Start(tilt, SetView); Memory.Start(); SavePicture.Start();
        }

        bool Key(KeyCode k)
        {
            if (legacyInput)
            {
                try { return Input.GetKeyDown(k); }
                catch (Exception e) { legacyInput = false; Plugin.L.LogInfo("Using the new input system: " + e.Message); }
            }
            var kb = UnityEngine.InputSystem.Keyboard.current;
            if (kb == null) return false;
            switch (k)
            {
                case KeyCode.F4: return kb.f4Key.wasPressedThisFrame;
                case KeyCode.F5: return kb.f5Key.wasPressedThisFrame;
                case KeyCode.F6: return kb.f6Key.wasPressedThisFrame;
                case KeyCode.F7: return kb.f7Key.wasPressedThisFrame;
                case KeyCode.F8: return kb.f8Key.wasPressedThisFrame;
                case KeyCode.F10: return kb.f10Key.wasPressedThisFrame;
                case KeyCode.F9: return kb.f9Key.wasPressedThisFrame;
            }
            return false;
        }

        void Update()
        {
            Cost.Frame(Time.unscaledTime); long from = Cost.Start();
            try { Tick(); }
            catch (Exception e)
            {
                // Keep running, but do not fill the log with the same error every frame.
                if (Time.unscaledTime < nextErrorLog) return;
                nextErrorLog = Time.unscaledTime + 5f; Plugin.L.LogError(e);
            }
            finally { Cost.Stop("everything before the picture", from); }
        }

        void Tick()
        {
            if (Time.unscaledTime >= nextSearch)
            {
                nextSearch = Time.unscaledTime + 1f;
                if (player == null)
                {
                    playerSprite = null; reported = false; DropLand(); mapId = -1;
                    var c = UObject.FindObjectOfType<FieldPlayerController>();
                    player = c != null ? c.fieldPlayer : null;
                    if (player != null) { foundAt = Time.unscaledTime; Plugin.L.LogInfo("Player found on a field map."); }
                }
                if (player != null && playerSprite == null) playerSprite = BiggestSprite(player.gameObject);
            }
            if (world != null && !world.Ready && world.Loading.IsCompleted)
            {
                int n = world.Loading.IsFaulted ? 0 : world.Loading.Result; var h = world.Head;
                if (n == 0) { Plugin.L.LogError("the 3D map file could not be read"); world = null; }
                else { world.W = h[0]; world.H = h[1]; world.Ox = h[2]; world.Oy = h[3]; world.Pitch = h[4]; world.Fov = h[5]; world.Tall = h[6]; if (world.GameW > 0f && world.GameH > 0f) { var from = world.Parts?.From ?? default; world.Sx = (world.W - world.GameW) * 0.5f - from.x; world.Sy = (world.GameH - world.H) * 0.5f + from.y; } world.Base = world.Sx; world.Ready = true; Plugin.L.LogInfo($"Read in {Time.unscaledTime - askedAt:F2} s."); liftSet = false; announced = false; fxLog = Time.unscaledTime + 4f; frames = Time.frameCount; framesFrom = Time.unscaledTime; Plugin.L.LogInfo($"3D map ready: {n} triangles, {h[0]}x{h[1]}, {(world.Land == null ? "flat" : "with heights")}, moved by {world.Sx:F0},{world.Sy:F0}."); }
            }
            if (march != null) { if (march.Tick()) { Plugin.L.LogInfo($"Read in {Time.unscaledTime - askedAt:F2} s."); fxLog = Time.unscaledTime + 4f; frames = Time.frameCount; framesFrom = Time.unscaledTime; } march.Sharpen(tilt ? Mathf.Clamp(Plugin.ResolutionScale.Value, 1, 12) : 0); }
            if (stage != null && stage.Tick()) { Plugin.L.LogInfo($"Read in {Time.unscaledTime - askedAt:F2} s."); fxLog = Time.unscaledTime + 4f; frames = Time.frameCount; framesFrom = Time.unscaledTime; }
            if (world != null && world.Castle != null) { world.Castle.Hero(player == null ? null : player.transform); world.Castle.Follow(tilt && world.Ready, OnMap); }
            LookAhead(); try { overworld.Tick(fieldMap, tilt && world != null, Mathf.Clamp(Plugin.ResolutionScale.Value, 1, 12)); } catch (Exception e) { overworld.Failed(e); }
            if (player != null && Time.unscaledTime >= nextSprites) { nextSprites = Time.unscaledTime + 0.25f; long from = Cost.Start(); FollowMap(); if (tilt && Time.unscaledTime >= nextSoft && crowd.Puffs.Count > 0) { nextSoft = Time.unscaledTime + 1f; SoftSmoke(); } Cost.Stop("watching the map", from); }
            if (player != null && !reported && Time.unscaledTime > foundAt + 3f) { reported = true; Report(); }

            long fight = Cost.Start(); try { battle.Tick(tilt ? GetFx() : fx, tilt); } catch (Exception e) { battle.Failed(e, fx); } Cost.Stop("watching for fights", fight);

            if (Key(KeyCode.F4) && fx != null) { fx.On = !fx.On; fxLog = Time.unscaledTime + 3f; frames = Time.frameCount; framesFrom = Time.unscaledTime; Plugin.L.LogInfo("Picture effects " + (fx.On ? "on" : "off") + "."); }
            if (fx != null && fxLog > 0f && Time.unscaledTime > fxLog) { Plugin.L.LogInfo($"Picture effects {(fx.On ? "on" : "off")}: {(Time.frameCount - frames) / (Time.unscaledTime - framesFrom):F0} frames a second; {fx.Status()}"); fxLog = 0f; }
            if (Key(KeyCode.F5)) { fx?.Forget(); Plugin.Cfg.Reload(); SetView(Plugin.TwoDHD.Value); mapId = -1; try { Story.Set(Plugin.Marks.Value); } catch (Exception e) { Plugin.L.LogError("marks: " + e.Message); } if (tilt) { SetResolution(false); SetResolution(true); } Plugin.L.LogInfo("Settings reloaded."); fxLog = Time.unscaledTime + 5f; frames = Time.frameCount; framesFrom = Time.unscaledTime; if (battle.Fighting) Plugin.L.LogInfo("A fight is on: GoTo, PutAt and Fight wait until it is over, or doors would stop working."); else if (!StartFight() && !Travel()) PutPlayer(); }
            if (coarse) { coarse = false; if (tilt) { fx?.Forget(); SetResolution(true); } }
            if (Key(KeyCode.F6)) SetView(!tilt);
            long choice = Cost.Start(); Choice.Tick(tilt); Cost.Stop("menu line", choice); if (fx != null) Memory.Tick(fieldMap != null && fieldMap.fieldController != null ? fieldMap.fieldController.filterManager : null, fx, tilt && player != null && world != null && world.Ready);
            if (Key(KeyCode.F7)) ToggleBlock();
            if (Key(KeyCode.F8)) Report();
            if (Key(KeyCode.F9)) Capture();
            if (Key(KeyCode.F10)) StartFilm();
        }

        /// <summary>2D-HD or the game's own flat picture: chosen in the game's configuration or with F6, and remembered for the next start.</summary>
        void SetView(bool hd)
        {
            if (tilt == hd) return; fx?.Forget(); tilt = hd; announced = false; SetResolution(tilt); if (!tilt) ShowLand(false); Plugin.TwoDHD.Value = hd; Plugin.L.LogInfo("2D-HD " + (hd ? "on" : "off") + ", camera hook calls so far: " + preCalls);
        }

        /// <summary>A test help: start a fight the way the game's own scripts do it.  True if it starts.</summary>
        bool StartFight()
        {
            if (player == null || !int.TryParse(Plugin.Fight.Value, out int party) || party < 1) return false;
            var game = UObject.FindObjectOfType<MainGame>(); var who = Last.Data.Master.MasterManager.Instance?.GetData<Last.Data.Master.MonsterParty>(party); if (game == null || game.eventProcedure == null || who == null) return false;
            game.eventProcedure.EventEncount(who, true, who.BattleBackgroundAssetId, 1, 0); Plugin.L.LogInfo($"Fight {party} starts, background {who.BattleBackgroundAssetId}."); return true;
        }

        /// <summary>A test help: go to another map the way the game's own scripts do it.  True if the journey starts.</summary>
        bool Travel()
        {
            var a = Plugin.GoTo.Value.Split(','); if (player == null || a.Length < 2 || !int.TryParse(a[0], out int map) || !int.TryParse(a[1], out int point)) return false;
            var fm = UObject.FindObjectOfType<FieldMap>(); if (fm != null && fm.mapManager != null && fm.mapManager.CurrentMapModel != null && fm.mapManager.CurrentMapModel.mapId == map) { var here = UObject.FindObjectOfType<MainGame>(); if (a.Length < 3 || here == null || here.eventProcedure == null) return false; here.eventProcedure.ExecuteScriptFromTimer(a[2].Trim()); Plugin.L.LogInfo($"Scene {a[2].Trim()} starts."); return true; }       // there already: PutAt may do its work
            var game = UObject.FindObjectOfType<MainGame>(); if (game == null || game.eventProcedure == null) { Plugin.L.LogInfo("GoTo works only while playing."); return false; }
            var to = new Last.Map.LoadData(); to.NextMapData(map, point, Last.Map.ViewType.Normal); game.eventProcedure.EventGotoMap(to, false, false); Plugin.L.LogInfo($"On the way to map {map}, entrance {point}."); return true;
        }

        /// <summary>A test help: put the player on a tile of the map they are on. The game itself then decides where they can walk.</summary>
        void PutPlayer()
        {
            var a = Plugin.PutAt.Value.Split(','); if (player == null || a.Length < 2 || !int.TryParse(a[0], out int x) || !int.TryParse(a[1], out int y)) return;
            if (world == null || !world.Ready) { Plugin.L.LogInfo("PutAt needs a map with a 3D world."); return; }
            bool upper = a.Length > 2 && a[2].Trim() == "upper"; var was = player.transform.position;
            player.transform.position = new Vector3(x * 16 + 8 - world.W * 0.5f + world.Sx, world.H * 0.5f - y * 16 - 8 + world.Sy, upper ? 149f : 249f);
            Plugin.L.LogInfo($"Player put on tile {x},{y} ({(upper ? "upper" : "ground")} level), was at {was}.");
        }

        static string Where(Transform t) { string s = t.gameObject.name; int n = 0; for (var u = t.parent; u != null && n < 7; u = u.parent, n++) s = u.gameObject.name + "/" + s; return s; }

        static SpriteRenderer BiggestSprite(GameObject go)
        {
            SpriteRenderer best = null; float area = 0;
            foreach (var r in go.GetComponentsInChildren<SpriteRenderer>(false))
            {
                if (r == null || r.sprite == null || !r.enabled) continue;
                var s = r.bounds.size; if (s.x * s.y > area) { area = s.x * s.y; best = r; }
            }
            return best;
        }

        // ---- camera ----------------------------------------------------------------------------
        /// <summary>The game borrows the map camera for one picture to draw the big map (Q): zoomed out to 512 and without the people's layer 0. That picture has to stay flat.</summary>
        static bool OnField(UCamera cam) => cam.name != "CameraTileMap" || (cam.cullingMask & 1) != 0;

        static bool Wanted(UCamera cam)
        {
            var want = Plugin.Cameras.Value.Trim();
            if (want == "auto") return cam.name == "CameraTileMap" || cam.name == "CameraUpperTransparentRT";
            return want.Split(',').Any(n => n.Trim() == cam.name);
        }

        /// <summary>What the game draws the tiles of its map with, or nothing in a scene that has only a painted picture.</summary>
        [HideFromIl2Cpp] static Material GameTiles() { foreach (var r in UObject.FindObjectsOfType<MeshRenderer>()) if (r != null && r.gameObject.layer == GameMapLayer && r.sharedMaterial != null && r.sharedMaterial.shader.name == "Last/MapOpaqueTileShader") return r.sharedMaterial; return null; }

        /// <summary>For a map without a 3D landscape. Some painted scenes have empty tiles all over, so a painting counts as well.</summary>
        [HideFromIl2Cpp] bool Painted(Material tiles) { if (tiles == null) return true; Stage.Find(paintings); return paintings.Count > 0; }

        /// <summary>Load the 3D landscape for the current map, if one has been built.</summary>
        void FollowMap()
        {
            float now = Time.unscaledTime; if (fieldMap == null || (!fieldMap.isActiveAndEnabled && now >= nextField)) { nextField = now + 1f; var found = UObject.FindObjectOfType<FieldMap>(); if (found != null) fieldMap = found; }      // while a menu or a fight is open the field is switched off, but it is still the same one
            var fm = fieldMap;
            var model = fm != null && fm.mapManager != null ? fm.mapManager.CurrentMapModel : null;
            FindSheet(fm, now);
            if (model == null) return; if (model.mapId == mapId) { if (terrain == null && world == null && stage == null && march == null && now >= nextPainted) { nextPainted = now + (now - shownAt < 3f ? 0.25f : 3f); painted = Painted(GameTiles()); } return; }
            var gameMat = GameTiles(); var file = Terrain.FileFor(Plugin.TerrainDir.Value, model.mapId); var attempt = Plugin.TryMap.Value.Trim(); if (attempt != "") file = Path.Combine(Plugin.TerrainDir.Value, attempt + ".world"); if (attempt != "" && !File.Exists(file)) file = null;
            bool walk = file != null && March.Is(Terrain.LineFor(Plugin.TerrainDir.Value, model.mapId)), scene = walk || Stage.Is(file); if (gameMat == null && file != null && !scene) return;       // the map is still loading: try again shortly
            mapId = model.mapId; Cost.Place = "map " + mapId; shownAt = now; painted = scene || file == null && Painted(gameMat); DropLand(); int light = 0; if (file != null && !scene) try { light = Story.Light(Plugin.TerrainDir.Value, mapId); } catch (Exception e) { Plugin.L.LogError("time of day: " + e.Message); }
            Plugin.L.LogInfo($"Map {mapId}: " + (file == null ? "no 3D landscape yet." : "loading " + Path.GetFileName(file) + (light == 1 ? ", by day." : light == 2 ? ", on a dull day." : "")));
            if (file == null) return;
            if (walk) { if (GetFx() != null) { march = new March(fx, file, Terrain.LineFor(Plugin.TerrainDir.Value, mapId)); askedAt = Time.unscaledTime; if (tilt) veil = 1f; } return; }
            if (scene) { if (GetFx() != null) { stage = new Stage(fx, file, Terrain.LineFor(Plugin.TerrainDir.Value, mapId)); askedAt = Time.unscaledTime; if (tilt) veil = 1f; } return; }
            if (file.EndsWith(".world")) { if (GetFx() != null) { var w = new World(); try { w.View = View.For(Plugin.TerrainDir.Value, mapId); } catch (Exception e) { Plugin.L.LogError("view: " + e.Message); } try { w.Ride = Ride.For(Plugin.TerrainDir.Value, mapId); } catch (Exception e) { Plugin.L.LogError("ride: " + e.Message); } try { w.Land = Heights.Load(Path.ChangeExtension(file, ".heights")); } catch (Exception e) { Plugin.L.LogError("heights: " + e.Message); } try { w.Smoke = Smoke.Load(Path.ChangeExtension(file, ".smoke")); } catch (Exception e) { Plugin.L.LogError("smoke: " + e.Message); } try { w.Parts = Parts.Load(Path.ChangeExtension(file, ".parts")); if (w.Parts != null && Terrain.From(Plugin.TerrainDir.Value, mapId) is Vector2 tile) w.Parts.From = tile; } catch (Exception e) { Plugin.L.LogError("parts: " + e.Message); } try { w.Castle = Castle.Load(Path.ChangeExtension(file, ".castle")); } catch (Exception e) { Plugin.L.LogError("castle: " + e.Message); } if (attempt == "") GameSize(fm, w); w.Loading = System.Threading.Tasks.Task.Run(() => fx.LoadWorld(file, w.Head, 0, light)); world = w; askedAt = Time.unscaledTime; if (tilt) veil = 1f; } return; }
            try
            {
                terrain = new Terrain(file, gameMat, 0);
                if (Plugin.PrintSeconds.Value > 0f) prints = new Footprints(terrain, 0);
                var cf = UObject.FindObjectOfType<CameraFollowing>();
                Plugin.L.LogInfo($"Landscape {terrain.Name} ready, region {terrain.RegionW}x{terrain.RegionH}" + (cf == null ? "" : $", game says {cf.mapSizeWidth}x{cf.mapSizeHeight}"));
            }
            catch (Exception e) { Plugin.L.LogError("landscape: " + e); DropLand(); }
        }

        // The game keeps its coloured sheets ready and switches them on when a flash or a fade begins.
        readonly Overworld overworld = new Overworld(); Vector3 middle; readonly List<Transform> sheets = new List<Transform>(); float nextSheets, shownAt;
        void FindSheet(FieldMap fm, float now)
        {
            if (now >= nextSheets || sheets.Exists(q => q == null))
            {
                nextSheets = now + 2f; sheets.Clear(); var top = fm != null && fm.fieldController != null && fm.fieldController.filterManager != null ? fm.fieldController.filterManager.rootTransform : null;
                if (top != null) foreach (var r in top.GetComponentsInChildren<MeshRenderer>(true)) if (r != null && r.gameObject.name == "FilterTexture") sheets.Add(r.transform);
                if (sheets.Count == 0) { var g = GameObject.Find("FilterTexture"); if (g != null) sheets.Add(g.transform); }
            }
            if (sheet != null && sheet.gameObject.activeInHierarchy) return; sheet = null; foreach (var q in sheets) if (q != null && q.gameObject.activeInHierarchy) { sheet = q; break; }
        }

        /// <summary>The game leaves out empty tiles at the edge of a map and puts the middle of what is left at 0,0. The 3D map has all tiles, so it has to be moved by half the difference, and further when the tiles that are left begin in the middle of the sheet (Parts.From).</summary>
        [HideFromIl2Cpp] void GameSize(FieldMap fm, World w)
        {
            try
            {
                var fc = fm.fieldController; if (fc == null) { Plugin.L.LogWarning("the game's map size is not known"); return; }
                w.GameW = fc.GetCollisionLayerWidth() * Tile; w.GameH = fc.GetCollisionLayerHeight() * Tile; var cf = UObject.FindObjectOfType<CameraFollowing>(); var c = fc.ConvertCellPositionToWorldPosition(new Vector3(0f, 0f, 0f));
                Plugin.L.LogInfo($"The game's map is {w.GameW}x{w.GameH}, its camera says {(cf == null ? "nothing" : cf.mapSizeWidth + "x" + cf.mapSizeHeight)}, first tile at {c.x:F0},{c.y:F0}.");
            }
            catch (Exception e) { w.GameW = w.GameH = 0f; Plugin.L.LogError("map size: " + e.Message); }
        }

        void DropLand()
        {
            if (prints != null) { prints.Dispose(); prints = null; }
            if (terrain != null) { terrain.Dispose(); terrain = null; }
            if (world != null) { world.Castle?.Leave(); try { world.Loading.Wait(); } catch { } fx?.DropWorld(); world = null; }
            if (stage != null) { stage.Drop(fx); stage = null; }
            if (march != null) { march.Drop(fx); march = null; marched = false; }
            fallers.Clear(); fellTime = -9f; calm = false; crowd.Forget(); Steps.Forget(); clouds.Forget();
        }

        /// <summary>The game draws each kind of smoke with a small camera of its own, one point to a map pixel. More points make it soft instead of blocky.</summary>
        void SoftSmoke()
        {
            var cams = UCamera.allCameras;
            for (int i = 0; i < cams.Length; i++)
            {
                if (cams[i] == null || cams[i].cullingMask != 1 << PuffPictureLayer) continue;
                var rt = cams[i].targetTexture; if (rt == null || rt.width > 256 || soft.ContainsKey(rt.GetInstanceID())) continue;
                soft[rt.GetInstanceID()] = (rt, rt.width, rt.height, rt.filterMode); int k = rt.width > 128 ? 4 : 8;
                Resize(rt, rt.width * k, rt.height * k); rt.filterMode = FilterMode.Bilinear;
            }
        }

        /// <summary>
        /// Puts every puff on its chimney or pipe, facing the camera. While the 3D map is drawn the layer that holds the smoke is switched off, and only what was placed
        /// here is let through, so new smoke cannot flash up in the wrong place.
        /// </summary>
        readonly float[] smokes = new float[64];
        void RaiseSmoke(Quaternion rot, Vector3 fwd)
        {
            if (fieldMain == null) return; var o = fieldMain.transform.position; float left = world.Sx - world.W * 0.5f - o.x, top = world.H * 0.5f + world.Sy - o.y; int n = 0;
            foreach (var t in crowd.Puffs)
            {
                if (t == null || !t.gameObject.activeInHierarchy || (world.Castle != null && world.Castle.Owns(t))) continue; var p = t.position; float x = p.x - left, y = top - p.y; bool shown = true; Vector3 to; if (world.Parts != null && world.Parts.Stir(x, y)) continue;
                if (world.Smoke == null || !world.Smoke.Find(x, y, out shown, out to)) { shown = true; var g = GroundAt(p.x + o.x, p.y + o.y, false); to = new Vector3(x, y - g.north, g.up + 6f); }
                if (!shown || Mathf.Abs(to.x + left) > 420f || Mathf.Abs(top - to.y) > 420f) continue;
                posed.Add(new Pose { t = t, pos = t.localPosition, rot = t.localRotation, scale = t.localScale });
                var k = t.localScale; t.localScale = new Vector3(k.x, k.y, k.z * 0.02f); t.rotation = rot * t.rotation; t.position = new Vector3(to.x + left, top - to.y, GroundZ - to.z) - fwd;
                t.gameObject.layer = 0; raised.Add(t.gameObject);
                if (n < 16 && t.gameObject.activeInHierarchy) { int i = n++ * 4; smokes[i] = to.x - world.Ox; smokes[i + 1] = world.Oy - to.y; smokes[i + 2] = to.z; smokes[i + 3] = Mathf.Max(t.GetComponent<MeshRenderer>().bounds.extents.x, 1f); }
            }
            if (world.Castle != null) n = world.Castle.Fires(smokes, q => new Vector2(q.x - world.Ox, world.Oy - q.y)); else if (world.Parts != null && world.Parts.Dives) n = world.Parts.Sand(smokes, q => new Vector2(q.x - world.Ox, world.Oy - q.y), q => world.Land == null ? 0f : world.Land.At(q.x, q.y, false).up); GetFx()?.Smoke(smokes, n);
        }

        readonly Dictionary<int, (float up, bool front)> seats = new Dictionary<int, (float, bool)>(); readonly HashSet<int> mounts = new HashSet<int>(); const float Tallest = 18.5f;      // the machines are taller than that, the birds are not

        /// <summary>
        /// The game draws a rider a little higher than the mount. That means "up in the saddle" and not "farther north", or the rider would stand behind the machine.
        /// </summary>
        void FindSeats()
        {
            seats.Clear(); mounts.Clear(); if (crowd.Riders.Count == 0) return;
            foreach (var (t, shadow, _, r) in crowd.There)
            {
                if (shadow || !crowd.Riders.TryGetValue(r.GetInstanceID(), out var seat) || seat == null) continue;
                foreach (var (m, dark, _, q) in crowd.There)
                    if (!dark && m.parent == seat) { var a = t.position; var b = m.position; seats[r.GetInstanceID()] = (Mathf.Clamp(a.y - b.y, 0f, 40f), a.z <= b.z); mounts.Add(q.GetInstanceID()); if (world != null && world.Ride != null && q.sprite != null && q.sprite.bounds.extents.y <= Tallest && !gone.Contains(q.GetInstanceID())) world.Ride.Bird(); break; }
            }
        }

        /// <summary>A drawing that belongs to nobody and lies on the layer of the smoke: the spark of a save point. It stands above the floor and shines by itself.</summary>
        // Save points: in 3D a small circle of light with a rim of moving water lies on the floor where the game draws its sparkle. The game still does the saving.
        readonly HashSet<int> lying = new HashSet<int>();
        // The flat game leaves a sleeper's eyes open. Nearly every hero has a picture with closed eyes, though. It is shown only while the 3D picture is drawn; the game never notices.
        readonly List<(SpriteRenderer r, Sprite own)> eyes = new List<(SpriteRenderer, Sprite)>(); readonly Dictionary<int, Sprite> asleep = new Dictionary<int, Sprite>(); readonly HashSet<int> sleepless = new HashSet<int>(); bool noSleep;
        void CloseEyes(SpriteRenderer r)
        {
            var own = r.sprite; if (own == null || own.texture == null) return; int id = own.texture.GetInstanceID(); if (sleepless.Contains(id)) return;
            if (!asleep.TryGetValue(id, out var shut) || shut == null)
            {
                shut = null; string sheet = own.texture.name;
                foreach (var o in Resources.FindObjectsOfTypeAll(Il2CppInterop.Runtime.Il2CppType.Of<UnityEngine.U2D.SpriteAtlas>()))
                {
                    var atlas = o.TryCast<UnityEngine.U2D.SpriteAtlas>(); if (atlas == null || atlas.name.Length == 0 || !sheet.Contains(atlas.name, StringComparison.OrdinalIgnoreCase)) continue;
                    var s = atlas.GetSprite("CloseEyes_00"); if (s != null && s.texture != null && s.texture.GetInstanceID() == id) { shut = s; break; }
                }
                if (shut == null) { sleepless.Add(id); Plugin.L.LogInfo("no closed eyes in " + sheet); return; }
                asleep[id] = shut;
            }
            eyes.Add((r, own)); r.sprite = shut;
        }
        const float SaveCircle = 11f; readonly HashSet<int> saveKnown = new HashSet<int>(); readonly List<(Vector3 at, bool upper)> savePoints = new List<(Vector3, bool)>(); readonly float[] circles = new float[8];
        bool IsSave(SpriteRenderer r) => Sparkles(r) && (saveKnown.Contains(r.GetInstanceID()) || (r.sprite != null && (r.sprite.name.Contains("b062", StringComparison.OrdinalIgnoreCase) || (r.sprite.texture != null && r.sprite.texture.name.Contains("b062", StringComparison.OrdinalIgnoreCase))) && saveKnown.Add(r.GetInstanceID())));
        void SendCircles()
        {
            int n = 0; var o = fieldMain.transform.position;
            foreach (var (at, upper) in savePoints) if (n < 2) { var m = OnMap(at + o); var g = GroundAt(at.x + o.x, at.y + o.y, upper); int i = n++ * 4; circles[i] = m.x - world.Ox; circles[i + 1] = world.Oy - m.y + g.north; circles[i + 2] = g.up; circles[i + 3] = SaveCircle; }
            fx.Save(circles, n);
        }

        static bool Sparkles(SpriteRenderer r) => r != null && r.gameObject.layer == EffectLayer;

        static bool Seen(SpriteRenderer r) => Crowd.Seen(r);

        /// <summary>
        /// Once a frame, before anything is drawn: who is there, and whom does the camera look at? That is the player, or in a story scene, where the game hides the
        /// player behind a stand-in, whoever is nearest to the middle of the picture.
        /// </summary>
        void LookAround(Vector3 c)
        {
            if (lookFrame == Time.frameCount) return; lookFrame = Time.frameCount; airs.Clear();
            faces.Clear(); gone.Clear(); plain.Clear(); shining.Clear(); stars.Clear(); savePoints.Clear(); leadRoot = null; float best = 90f; bool mine = false, gates = world != null && world.Ready && world.Parts != null && fieldMain != null && world.Parts.AskGates(), things = world != null && world.Ready && world.Smoke != null && fieldMain != null, lights = world != null && world.Ready && world.Parts != null && world.Parts.HasLights; var o = gates || things ? fieldMain.transform.position : Vector3.zero;
            foreach (var (t, shadow, root, r) in crowd.There)
            {
                if (shadow) continue; if (world != null && world.Ready && IsSave(r)) { gone.Add(r.GetInstanceID()); savePoints.Add((t.position, t.position.z < UpperZ)); continue; } if (things && Sparkles(r)) { var m = OnMap(t.position + o); char s = world.Smoke.At(m.x, m.y); if (s == '-') { gone.Add(r.GetInstanceID()); continue; } if (s == '=') plain.Add(r.GetInstanceID()); }      // things the 3D place has itself, such as a boulder, and things that do not shine
                if (world != null && world.Ready && (world.View != null && world.View.Waits(root) || world.Ride != null && world.Ride.Beyond((root == null ? t : root).position.y - c.y))) { gone.Add(r.GetInstanceID()); continue; }      /* asked for the feet, so that a bird and its rider always stay together */ if (world != null && world.Ready && world.Castle != null && world.Castle.Is(root)) { gone.Add(r.GetInstanceID()); continue; } if (gates && root != player.transform && world.Parts.IsGate(r, OnMap(t.position + o))) { gone.Add(r.GetInstanceID()); continue; } faces.Add(r); if (lights) { int l = world.Parts.Light(r); if (l > 0) { stars[r.GetInstanceID()] = l; continue; } } if (gates && world.Parts.HasGlows && world.Parts.Glows(r, OnMap(t.position + o))) { shining.Add(r.GetInstanceID()); continue; } if (root == null || mine || Sparkles(r) || crowd.Signs.Contains(r.GetInstanceID()) || crowd.Riders.ContainsKey(r.GetInstanceID())) continue;
                var at = t.position; float dx = Mathf.Abs(at.x - c.x), dy = Mathf.Abs(at.y - c.y); if (dx > 170f || dy > 110f || r.color.a < 0.05f) continue;
                if (root == player.transform) { mine = true; leadRoot = root; leadAt = at; }
                else if (dx + dy < best) { best = dx + dy; leadRoot = root; leadAt = at; }
            }
            leadUp = 0f; if (leadRoot != null) { var air = InAir(leadRoot); leadAt.x += air.east; leadAt.y += air.north; leadUp = air.up; }      // where they are drawn, also in the middle of a hop or a fall
            leadMine = mine; Hold(mine, c);
        }

        /// <summary>
        /// When a story scene swaps the player for a stand-in, nobody is there for a moment, and somebody far below would become the one to look at. So the camera
        /// waits up to 0.6 seconds for the stand-in before it turns to another person. After a cut to another place that spot is far outside the picture, and then there is nothing to wait for.
        /// </summary>
        void Hold(bool mine, Vector3 c)
        {
            leadHeld = false; if (fieldMain == null) return; var o = fieldMain.transform.position; float now = Time.unscaledTime;
            var at = new Vector2(leadAt.x + o.x, leadAt.y + o.y);
            if (!mine && now - heldTime < 0.6f && Mathf.Abs(heldAt.x - o.x - c.x) < 130f && Mathf.Abs(heldAt.y - o.y - c.y) < 90f && (leadRoot == null || (at - heldAt).sqrMagnitude > 24f * 24f)) { leadHeld = true; leadAt = new Vector3(heldAt.x - o.x, heldAt.y - o.y, leadAt.z); leadUp = 0f; return; }
            if (leadRoot == null) return; heldAt = at; heldHeight = HeightOf(leadRoot, leadAt); heldTime = now;
        }

        [HideFromIl2Cpp] (float up, float north) LeadHeight() => leadHeld ? heldHeight : HeightOf(leadRoot, leadAt);

        // Nothing the game relies on stays changed: everything set here is put back as soon as the picture is drawn.
        void OnPre(UCamera cam) { long from = Cost.Start(); Prepare(cam); Cost.Stop("setting up the cameras", from); }
        void Prepare(UCamera cam)
        {
            preCalls++;
            if (cam == null) return;
            try { Choice.Glass(cam); } catch (Exception e) { Choice.Failed(e); }
            try { if (battle.Before(cam, fx)) return; } catch (Exception e) { battle.Failed(e, fx); return; }
            if (player == null) return;
            try
            {
                if (march != null && tilt && cam.name == March.Eye) { if (fieldMain == null) FindFieldMain(); if (fieldMain != null) try { marched = true; march.Before(cam, fx, fieldMain.transform.position.y); } catch (Exception e) { Plugin.L.LogError("march: " + e); try { march.After(cam, fx); march.Drop(fx); } catch { } march = null; marched = false; } return; }
                bool far = overworld.On && cam.name == March.Eye; if (!Wanted(cam) && !far) return;      // far: the game's camera for the world map
                if (cam.name == "CameraTileMap" && setups < 40)
                {
                    var now = (cam.cullingMask, cam.transform.position, cam.orthographicSize, cam.targetTexture == null ? "screen" : $"{cam.targetTexture.name} {cam.targetTexture.width}x{cam.targetTexture.height}");
                    if (!now.Equals(setup)) { setup = now; setups++; Plugin.L.LogInfo($"Map camera: mask 0x{now.Item1:X}, position {now.Item2}, size {now.Item3}, picture {now.Item4}, field at {(fieldMain == null ? "?" : fieldMain.transform.position.ToString())}"); }
                }
                if (!OnField(cam)) return;
                bool own = tilt && world != null && world.Ready, land = own || (tilt && terrain != null), main = far || cam.name == "CameraTileMap"; if (far && (!own || cam.targetTexture == null || cam.targetTexture.depth == 0)) return; if (far) BirdPicture.Whole(cam);
                PlaceBlock(land);
                if (!tilt) return;
                if (cam.name == "CameraTileMap") { Memory.Hide(fieldMap != null && fieldMap.fieldController != null ? fieldMap.fieldController.filterManager : null); var rt = cam.targetTexture; if (rt != null && rt.name == MapPicture && rt.width < 320 * Mathf.Clamp(Plugin.ResolutionScale.Value, 1, 12)) coarse = true; }      // the game makes a new, small picture after a loaded save or a visit to the world map
                if (land || stage != null) { long from = Cost.Start(); crowd.Look(); if (far) { if (fieldMain == null) FindFieldMain(); if (fieldMain == null) return; overworld.Lay(crowd.There, fieldMain.transform.position); } Cost.Stop("people", from); }
                if (stage != null) { try { stage.Before(cam, fx, crowd.All); staged = cam.name == "CameraTileMap"; } catch (Exception e) { StageFailed(e); } }
                if (painted) return; var mid = middle = far ? new Vector3(0f, 0f, -50f) : cam.transform.position; if (land) LookAround(mid);
                int id = cam.GetInstanceID();
                if (saved.ContainsKey(id)) return;
                saved[id] = new Saved { sort = cam.transparencySortMode, axis = cam.transparencySortAxis, mask = cam.cullingMask, terrain = land };

                if (own && world.Ride != null) { if (fieldMain == null) FindFieldMain(); if (fieldMain != null) { world.Ride.Go(fieldMap != null ? fieldMap.fieldController : null, mid.x + fieldMain.transform.position.x - world.Base + world.W * 0.5f); world.Sx = world.Base - world.Ride.At; } }      // the land moves, and with it the place where everybody is on the map
                View away = own && world.View != null && world.View.Moves ? world.View : null; if (away != null && fieldMain == null) FindFieldMain(); if (fieldMain == null) away = null;
                if (away != null) { away.Look(OnMap(mid + fieldMain.transform.position).y / Tile - 0.5f); world.Pitch = away.Pitch; world.Tall = away.Tall; }
                float wide = 0f; Vector3 wideAt = default; if (own && world.Castle != null && away != null) { wide = world.Castle.Away(out wideAt, out float wp, out float wt); world.Pitch = Mathf.Lerp(world.Pitch, wp, wide); world.Tall = Mathf.Lerp(world.Tall, wt, wide); }
                float fov = own ? world.Fov : Mathf.Clamp(Plugin.Fov.Value, 5f, 90f);
                float half = own ? world.Tall * 0.5f : cam.orthographicSize / Mathf.Max(0.2f, land ? Plugin.LandZoom.Value : Plugin.Zoom.Value);
                float dist = half / Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad), depth = dist * (away != null ? away.Far : 4f);
                var c = mid; bool falling = own && calm && fieldMain != null && Time.unscaledTime - fellTime < 1.2f;
                if (falling) { var o = fieldMain.transform.position; c = new Vector3(calmAt.x - o.x, calmAt.y - o.y, c.z); }      // somebody falls into a hole: the camera stays at its edge
                else if (own) { Climb(c); calm = fieldMain != null; if (calm) { var o = fieldMain.transform.position; calmAt = new Vector2(c.x + o.x, c.y + o.y); } }
                else calm = false;
                var pivot = away != null ? new Vector3(c.x, c.y + away.North, GroundZ - away.Height) : new Vector3(c.x, c.y + (own ? liftNorth : 0f), GroundZ - (own ? lift : 0f)); if (wide > 0f) { var o = fieldMain.transform.position; pivot = Vector3.Lerp(pivot, new Vector3(wideAt.x + world.Sx - world.W * 0.5f - o.x, world.H * 0.5f - wideAt.y + world.Sy - o.y, GroundZ - wideAt.z), wide); }
                var rot = Quaternion.Euler(own ? world.Pitch - 90f : land ? -Plugin.LandTilt.Value : -Plugin.Tilt.Value, 0f, 0f);
                var fwd = rot * Vector3.forward;
                var view = Matrix4x4.Scale(new Vector3(1, 1, -1)) * Matrix4x4.TRS(pivot - fwd * dist, rot, Vector3.one).inverse;
                if (!land) view = view * (Matrix4x4.Translate(new Vector3(0, 0, GroundZ)) * Matrix4x4.Scale(new Vector3(1, 1, Flatten)) * Matrix4x4.Translate(new Vector3(0, 0, -GroundZ)));
                cam.worldToCameraMatrix = view;
                cam.projectionMatrix = Matrix4x4.Perspective(fov, cam.aspect, dist * 0.2f, depth);
                cam.transparencySortMode = TransparencySortMode.CustomAxis;
                cam.transparencySortAxis = land ? fwd : new Vector3(0, 0, 1);
                if (land)
                {
                    if (own) clouds.Hide(); cam.cullingMask &= ~((1 << GameMapLayer) | (1 << UpperMapLayer) | (1 << CeilingLayer));     // all flat layers, or see-through ones would float in the air
                    if (main)
                    {
                        fxNear = dist * 0.2f; fxFar = depth; fxFocus = dist;
                        if (falling) fxFocus = calmFocus; else if (away != null) { }
                        else if (leadRoot != null || leadHeld) { var s = own ? LeadHeight() : default; fxFocus = dist + Vector3.Dot(new Vector3(leadAt.x, leadAt.y + s.north, GroundZ - s.up - leadUp) - pivot, fwd); if (own && world.Castle != null && fieldMain != null) { var o = fieldMain.transform.position; var eye = pivot - fwd * dist; var w = OnMap(new Vector3(leadAt.x + o.x, leadAt.y + s.north + o.y, 0f)); var e = OnMap(new Vector3(eye.x + o.x, eye.y + o.y, 0f)); fxFocus *= 1f - world.Castle.Covered(new Vector3(w.x, w.y, s.up + leadUp + 14f), new Vector3(e.x, e.y, GroundZ - eye.z)); } }
                        calmFocus = fxFocus; ShowLand(true); long stand = Cost.Start(); StandUp(fwd, pivot - fwd * dist); Cost.Stop("standing people up", stand); cam.cullingMask &= ~(1 << SheetLayer); if (own) { cam.cullingMask &= ~(1 << EffectLayer); RaiseSmoke(rot, fwd); long start = Cost.Start(); StartWorld(cam, view, pivot - fwd * dist); Cost.Stop("handing over", start); } if (far) cam.cullingMask = 1;
                    }
                }
                if (!announced) { announced = true; Plugin.L.LogInfo($"Tilting '{cam.name}', distance {dist:F1}, 3D landscape {land}, own renderer {own}, drawings {crowd.All.Count}"); }
            }
            catch (Exception e) { Plugin.L.LogError("tilt: " + e); tilt = false; }
        }

        /// <summary>The coloured sheet for flashes and fades belongs over the whole picture, not on the ground of the 3D map. So it is left out there and drawn over the finished picture, the way the game would.</summary>
        void DrawSheet(UCamera cam)
        {
            if (sheetBroken || sheet == null || !sheet.gameObject.activeInHierarchy) return; var r = sheet.GetComponent<MeshRenderer>(); if (r == null || !r.enabled || r.sharedMaterial == null) return;
            if (sheetDraw == null) sheetDraw = new UnityEngine.Rendering.CommandBuffer(); sheetDraw.Clear(); sheetDraw.SetViewProjectionMatrices(cam.worldToCameraMatrix, cam.projectionMatrix);
            sheetDraw.Internal_DrawRenderer(r, r.sharedMaterial, 0, -1); var was = RenderTexture.active; RenderTexture.active = cam.targetTexture; Graphics.ExecuteCommandBuffer(sheetDraw); RenderTexture.active = was;
        }

        /// <summary>A change of map is noticed at once, not only with the next look at the people, so that reading the 3D map starts while the picture is still black.</summary>
        void LookAhead()
        {
            bool wait = tilt && (fx != null && (world != null || stage != null || march != null) && fx.Busy() > 0 || world != null && !world.Ready || stage != null && stage.Loading || march != null && march.Loading) && Time.unscaledTime - askedAt < 6f;
            if (dark && !wait) Plugin.L.LogInfo($"Shown after {Time.unscaledTime - askedAt:F2} s."); dark = wait;
            if (wait) veil = 1f; else if (veil > 0f) veil = Mathf.Max(0f, veil - Mathf.Min(Time.unscaledDeltaTime, 0.04f) / 0.35f);
            if (player == null || fieldMap == null || Time.unscaledTime < nextLook) return; nextLook = Time.unscaledTime + 0.03f;
            var model = fieldMap.mapManager != null ? fieldMap.mapManager.CurrentMapModel : null; if (model != null && model.mapId != mapId) FollowMap();
        }

        /// <summary>Black over the scene, under the game's own windows and texts.</summary>
        void Veil(UCamera cam)
        {
            if (veil <= 0f) return;
            try
            {
                if (black == null) black = new Material(Shader.Find("Sprites/Default")); var was = RenderTexture.active; RenderTexture.active = cam.targetTexture; GL.PushMatrix(); GL.LoadOrtho(); black.SetPass(0); GL.Begin(7); GL.Color(new Color(0f, 0f, 0f, veil));
                GL.Vertex3(0f, 0f, 0f); GL.Vertex3(0f, 1f, 0f); GL.Vertex3(1f, 1f, 0f); GL.Vertex3(1f, 0f, 0f); GL.End(); GL.PopMatrix(); RenderTexture.active = was;
            }
            catch (Exception e) { veil = 0f; askedAt = -9f; Plugin.L.LogError("veil: " + e.Message); }
        }

        void ShowLand(bool on)
        {
            if (terrain == null || terrain.Go == null) return;
            if (on && fieldMain == null) FindFieldMain();
            if (on && fieldMain != null) { var o = fieldMain.transform.position; terrain.Go.transform.position = new Vector3(-o.x, -o.y, GroundZ); }
            if (terrain.Go.activeSelf != on) terrain.Go.SetActive(on);
        }

        /// <summary>
        /// Stand every character upright on the spot where its feet are, like a cardboard cut-out facing south and leaning back a little. It is made taller by
        /// exactly as much as the camera angle shortens it, so it looks the same as before but passes behind and in front of things correctly.
        /// </summary>
        void StandUp(Vector3 fwd, Vector3 eye)
        {
            posed.Clear(); placing.Clear(); ids.Clear(); raised.Clear(); aloft.Clear(); FindSeats();
            foreach (var (t, shadow, root, r) in crowd.There)
            {
                posed.Add(new Pose { t = t, pos = t.localPosition, rot = t.localRotation, scale = t.localScale });
                placing.Add((t, t.position, shadow, root, r)); if (!shadow) ids.Add(t.GetInstanceID());
            }
            if (prints != null && fieldMain != null)
            {
                var o = fieldMain.transform.position;
                foreach (var (t, p, shadow, _, _) in placing) if (shadow) prints.Track(t.GetInstanceID(), p.x + o.x, p.y + o.y);
                prints.Refresh();
            }
            float lean = Mathf.Clamp(Plugin.LeanBack.Value, 0f, 60f);
            float stretch = 1f / Mathf.Max(0.2f, Mathf.Cos((90f - lean - (world != null && world.Ready ? 90f - world.Pitch : Plugin.LandTilt.Value)) * Mathf.Deg2Rad)), feet = Plugin.FeetBelow.Value;
            var south = Quaternion.Euler(lean - 90f, 0f, 0f);
            lying.Clear(); bool beds = world != null && world.Ready && world.Parts != null && world.Parts.HasBeds && fieldMain != null;
            if (beds) { sleepers.Clear(); foreach (var (_, p, shadow, root, _) in placing) if (!shadow && root != null) sleepers.Add((root.GetInstanceID(), OnMap(p + fieldMain.transform.position))); world.Parts.Sleepers(sleepers); }
            airs.Clear(); if (fieldMain != null) foreach (var (t, p, shadow, root, r) in placing) if (!shadow && root != null && !crowd.Signs.Contains(r.GetInstanceID()) && t.parent != null && !ids.Contains(t.parent.GetInstanceID())) Steps.Lift(root.GetInstanceID(), p.y + fieldMain.transform.position.y - root.position.y);
            foreach (var (t, drawn, shadow, root, r) in placing)
            {
                var p = drawn; float seated = 0f, before = 0f; if (seats.TryGetValue(r.GetInstanceID(), out var s)) { seated = s.up; before = s.front ? 0.6f : -0.6f; p.y -= seated; }
                var air = shadow || root == null ? default : InAir(root); p.x += air.east; p.y += air.north;
                if (shadow) { t.position = new Vector3(p.x, p.y, world != null && world.Ready ? GroundZ + 60f : GroundZ - 0.5f); continue; }      // rebuilt maps cast their own shadows
                if (gone.Contains(r.GetInstanceID())) { t.position = new Vector3(p.x, p.y, GroundZ + 900f); continue; }                       // this one stands there in 3D
                if (crowd.Signs.Contains(r.GetInstanceID())) { HangSign(t, p, root, r, south, stretch, eye); continue; }
                float order = Mathf.Clamp(GroundZ - p.z, -20f, 120f) * 0.02f;   // keep the game's own front-to-back order
                t.rotation = south;
                var up = t.parent;                                             // a part inside another part is already stretched with it
                if (up == null || !ids.Contains(up.GetInstanceID())) { var k = t.localScale; t.localScale = new Vector3(k.x, k.y * stretch, k.z); }
                float foot = feet; if (Sparkles(r)) { foot += r.sprite.pivot.y / r.sprite.pixelsPerUnit + (plain.Contains(r.GetInstanceID()) ? 0f : 2f); t.gameObject.layer = 0; raised.Add(t.gameObject); }      // the layer of the smoke is not drawn: see RaiseSmoke
                float slid = Falling(t, p); var at = slid > 0f ? GroundAt(p.x + fieldMain.transform.position.x, p.y + fieldMain.transform.position.y + slid, p.z < UpperZ) : HeightOf(root, p); if (slid > 0f) at.up -= Parts.Drop(slid); if (air.up > 1f) { aloft.Add((new Vector3(p.x, p.y + at.north, at.up), r.sprite.bounds.extents.x)); at.up += air.up; }
                t.position = new Vector3(p.x, p.y + slid + at.north - Plugin.FeetSouth.Value, GroundZ - at.up - foot * stretch) - fwd * (order + before + Plugin.SpriteLift.Value) + south * Vector3.up * (seated * stretch);
                if (beds && root != null)                                      // whoever steps onto a bed lies down in it
                {
                    var m = OnMap(p + fieldMain.transform.position); float lie = world.Parts.Lying(root.GetInstanceID(), m, out var bed, out float back); if (lie <= 0f) continue; lying.Add(r.GetInstanceID()); if (lie >= 1f && !noSleep) try { CloseEyes(r); } catch (Exception e) { noSleep = true; Plugin.L.LogError("closed eyes: " + e.Message); }
                    float tall = Mathf.Lerp(stretch, 1f, lie); var k = t.localScale; t.localScale = new Vector3(k.x, k.y / stretch * tall, k.z); t.rotation = Quaternion.Euler(Mathf.Lerp(lean - 90f, -back, lie), 0f, 0f);
                    t.position = Vector3.Lerp(t.position, new Vector3(p.x + bed.x - m.x, p.y + m.y - bed.y, GroundZ - bed.z) + t.rotation * Vector3.up * (foot * tall), lie) + new Vector3(0f, 0f, -5f * Mathf.Sin(lie * Mathf.PI));      // over the edge, not through it
                }
            }
        }

        /// <summary>
        /// The game's signs belong to no place on the floor. The "!" floats over the player's head, wherever the chest is, and the "..." over whoever there is to talk to.
        /// Both hang a little nearer to the camera along the line of sight, so nothing covers them and they still look as large as before.
        /// </summary>
        void HangSign(Transform t, Vector3 p, Transform root, SpriteRenderer r, Quaternion south, float stretch, Vector3 eye)
        {
            var owner = root.parent != null ? root.parent : root; float side = 0f; var o = fieldMain == null ? Vector3.zero : fieldMain.transform.position; const float Near = 0.10f;
            if (leadMine && r.sprite.name.Contains("Exclamation")) { side = player.transform.position.x - owner.position.x; owner = player.transform; }
            var g = HeightOf(owner, p);
            var air = InAir(owner); float foot = owner.position.y + air.north - o.y - 8f, tall = Mathf.Clamp(p.y - foot, owner.GetComponent<Last.Entity.Field.FieldCharaEntity>() != null ? 42f : 26f, 60f); if (owner == player.transform) tall = 42f; var at = new Vector3(p.x + side + air.east, foot + g.north - Plugin.FeetSouth.Value, GroundZ - g.up - air.up - tall * stretch);
            var k = t.localScale; t.localScale = new Vector3(k.x * (1f - Near), k.y * (1f - Near) * stretch, k.z); t.rotation = south; t.position = Vector3.Lerp(at, eye, Near);
        }

        // ---- in the air -------------------------------------------------------------------------
        // For everybody in this picture who hops, falls in from above or was put somewhere else in one go: how far from the game's own place they are drawn, and how high above the ground.
        readonly Dictionary<int, (float east, float north, float up)> airs = new Dictionary<int, (float, float, float)>(); readonly List<(Vector3 at, float wide)> aloft = new List<(Vector3, float)>(); readonly List<(int who, Vector2 at)> sleepers = new List<(int, Vector2)>();
        [HideFromIl2Cpp] (float east, float north, float up) InAir(Transform root)
        {
            if (world == null || !world.Ready || fieldMain == null) return default; int id = root.GetInstanceID(); if (airs.TryGetValue(id, out var a)) return a;
            var q = root.position; float hop = Steps.Up(id); a = (0f, -hop, hop);
            if (world.Parts != null && world.Parts.HasFalls && world.Parts.Drops(OnMap(q), () => root.GetComponent<Last.Entity.Field.FieldEntity>()?.GetCurrentAnimKey(), out float south, out float up)) a = (0f, -south, up);
            else if (root != player.transform) { var late = Steps.Behind(id, new Vector2(q.x, q.y - hop)); a.east = late.x; a.north += late.y; } if (world.Ride != null) { var apart = world.Ride.Spread(q.x + a.east - world.Base + world.W * 0.5f, world.H * 0.5f - q.y - a.north - hop + world.Sy); a.east += apart.x; a.north += apart.y; }
            airs[id] = a; return a;
        }

        // ---- heights ---------------------------------------------------------------------------
        /// <summary>How high the ground is at a place in the game's own map coordinates (its middle is 0,0 and y points north).</summary>
        Vector2 OnMap(Vector3 p) => new Vector2(p.x - world.Sx + world.W * 0.5f, world.H * 0.5f - p.y + world.Sy);      // where one of the game's people or things is on the original map
        [HideFromIl2Cpp] (float up, float north) GroundAt(float x, float y, bool upper) => world == null || world.Land == null ? default : (world.Castle?.Bare ?? world.Land).At(x - world.Sx + world.W * 0.5f, world.H * 0.5f - y + world.Sy, upper || world.TryUpper);

        /// <summary>
        /// How far a drawing has slid south from the middle of a hole it stepped on (see Parts.OnHole), 0 for everybody else. At the end of the scene the game swaps
        /// the stand-in for the player: whoever appears on the very same spot goes on falling.
        /// </summary>
        float Falling(Transform t, Vector3 drawn)
        {
            if (world == null || !world.Ready || world.Parts == null || fieldMain == null) return 0f;
            var at = OnMap(drawn + fieldMain.transform.position); int id = t.GetInstanceID(); float now = Time.unscaledTime;
            if (!fallers.TryGetValue(id, out var f))
            {
                if (now - fellTime < 2f && (at - fellAt).sqrMagnitude < 4f) f = (at.x, fellMiddle);
                else if (world.Parts.OnHole(at, out float middle)) f = (at.x, middle);
                else return 0f;
                fallers[id] = f;
            }
            float slid = at.y - f.middle;
            if (Mathf.Abs(at.x - f.x) > 1f || slid < -12f || slid > 60f) { fallers.Remove(id); return 0f; }
            if (slid < 0.5f) return 0f;
            fellTime = now; fellAt = at; fellMiddle = f.middle; return slid;
        }

        /// <summary>How high somebody stands. Goes by where the game has the person, not by the drawing, so a jump or a sign over the head does not count as a step north.</summary>
        [HideFromIl2Cpp] (float up, float north) HeightOf(Transform root, Vector3 drawn)
        {
            if (world == null || !world.Ready || world.Land == null || fieldMain == null) return default;
            var o = fieldMain.transform.position;
            if (root == null) return GroundAt(drawn.x + o.x, drawn.y + o.y, drawn.z < UpperZ);
            var q = root.position; var air = InAir(root);
            if (world.Castle != null) { float mx = q.x - world.Sx + world.W * 0.5f, my = world.H * 0.5f - q.y + world.Sy; if (world.Castle.Leaps(root, mx, my, out float high, out _, out var land, out float t)) { var g = world.Land.At(land.x, land.y, false); return (Mathf.Lerp(high, g.up, t * t), g.north * t); } }
            return GroundAt(q.x + air.east, q.y + air.north + 2f, q.z < UpperZ);       // the game draws people 2 units north of the middle of their tile; the same for all parts of a person
        }

        /// <summary>Once a frame: a trial map gets its place, and the camera rises and sinks softly with the player.</summary>
        void Climb(Vector3 c)
        {
            if (liftFrame == Time.frameCount) return; liftFrame = Time.frameCount;
            if (fieldMain == null) FindFieldMain(); if (fieldMain == null) return;
            var q = player.transform.position; var o = fieldMain.transform.position;
            if (!world.Moved)
            {
                world.Moved = true;
                if (Plugin.TryMap.Value.Trim() != "")                                    // a trial on another map: put the player on the wanted tile
                {
                    var a = Plugin.TryAt.Value.Split(','); if (a.Length < 2 || !int.TryParse(a[0], out int x) || !int.TryParse(a[1], out int y)) { x = 15; y = 14; }
                    world.TryUpper = a.Length > 2 && a[2].Trim() == "upper"; world.Sx = q.x - (x * 16 + 8 - world.W * 0.5f); world.Sy = q.y - (world.H * 0.5f - y * 16 - 8);
                }
            }
            var goal = world.Land == null ? default : leadRoot != null || leadHeld ? LeadHeight() : GroundAt(c.x + o.x, c.y + o.y, false);
            var at = new Vector2(c.x + o.x, c.y + o.y); float now = Time.unscaledTime;
            float keep = !liftSet || (at - liftAt).sqrMagnitude > 48f * 48f ? 0f : MathF.Exp(-9f * Mathf.Min(0.1f, now - liftTime));
            lift = goal.up + (lift - goal.up) * keep; liftNorth = goal.north + (liftNorth - goal.north) * keep;
            liftSet = true; liftAt = at; liftTime = now;
        }

        void OnPost(UCamera cam) { long from = Cost.Start(); Finish(cam); Cost.Stop("after the cameras", from); }
        void Finish(UCamera cam)
        {
            if (cam == null) return;
            if (film != null && cam.targetTexture == null && cam.name == "CameraFrontFilter") FilmFrame();
            try { battle.After(cam, fx); } catch (Exception e) { battle.Failed(e, fx); }
            if (marched && cam.name == March.Eye) { marched = false; march?.After(cam, fx); Veil(cam); return; }
            if (staged && cam.name == "CameraTileMap") { staged = false; stage?.After(cam); Veil(cam); }
            int id = cam.GetInstanceID(); bool far = cam.name == March.Eye;
            if (!saved.TryGetValue(id, out var s)) { if (far) { overworld.Lift(); if (overworld.On) Veil(cam); } return; }
            saved.Remove(id); clouds.Show();
            cam.ResetWorldToCameraMatrix(); cam.ResetProjectionMatrix();
            cam.transparencySortMode = s.sort; cam.transparencySortAxis = s.axis; cam.cullingMask = s.mask;
            if (!far && cam.name != "CameraTileMap") return; if (!s.terrain) { Veil(cam); return; }
            if (world != null && world.Ready) { try { fx?.EndWorld(); } catch (Exception e) { WorldFailed(e); } } else DrawFx(cam);
            foreach (var (r, own) in eyes) if (r != null) r.sprite = own;
            eyes.Clear(); foreach (var p in posed) if (p.t != null) { p.t.localPosition = p.pos; p.t.localRotation = p.rot; p.t.localScale = p.scale; }
            foreach (var g in raised) if (g != null) g.layer = EffectLayer; raised.Clear();
            posed.Clear(); if (far) overworld.Lift();
            try { DrawSheet(cam); } catch (Exception e) { Plugin.L.LogError("flash: " + e.Message); sheetBroken = true; }
            Veil(cam);
        }

        [HideFromIl2Cpp] Fx GetFx()
        {
            if (fxTried) return fx;
            fxTried = true; var file = Path.Combine(BepInEx.Paths.PluginPath, "FF6TwoDHD", "ff6fx.native");
            if (!File.Exists(file)) { Plugin.L.LogInfo("No picture effects: " + file + " is missing."); return null; }
            try { fx = new Fx(file); fxLog = Time.unscaledTime + 3f; frames = Time.frameCount; framesFrom = Time.unscaledTime; Plugin.L.LogInfo("Picture effects loaded."); } catch (Exception e) { Plugin.L.LogError("picture effects: " + e); }
            return fx;
        }

        [HideFromIl2Cpp] void StageFailed(Exception e) { Plugin.L.LogError("scene in 3D: " + e); try { stage?.Drop(fx); } catch { } stage = null; }

        [HideFromIl2Cpp] void WorldFailed(Exception e) { Plugin.L.LogError("3D map: " + e); try { fx?.DropWorld(); } catch { } world = null; }

        /// <summary>Tell the renderer where the camera is and who stands where. Its own units: map pixels, z up, moved by Ox and Oy.</summary>
        void StartWorld(UCamera cam, Matrix4x4 view, Vector3 eye)
        {
            try
            {
                if (fieldMain == null) FindFieldMain(); if (fieldMain == null) return;
                var o = fieldMain.transform.position; 
                float tx = world.Ox - world.W * 0.5f - o.x + world.Sx, ty = world.H * 0.5f - world.Oy - o.y + world.Sy;
                var place = Matrix4x4.identity; place.m03 = tx; place.m13 = ty; place.m22 = -1f; place.m23 = GroundZ;
                Vector3 Back(Vector3 v) => new Vector3(v.x - tx, v.y - ty, GroundZ - v.z);
                nearby.Clear(); float reach = Mathf.Max(1f, world.Tall / 240f);
                foreach (var r in faces)
                {
                    if (r == null || !r.enabled || r.sprite == null || !r.gameObject.activeInHierarchy) continue;
                    var at = r.transform.position; float dx = Mathf.Abs(at.x - eye.x), dy = Mathf.Abs(at.y - middle.y); if (dx < 270f * reach && dy < 230f * reach) nearby.Add((dx + dy, r));
                }
                nearby.Sort((a, b) => a.far.CompareTo(b.far)); int n = Mathf.Min(32, nearby.Count);
                for (int i = 0; i < n; i++)
                {
                    var r = nearby[i].r; var b = r.sprite.bounds; var c = b.center; var e = b.extents; var t = r.transform;
                    Vector3 lo = Back(t.TransformPoint(new Vector3(c.x, c.y - e.y, 0f))), hi = Back(t.TransformPoint(new Vector3(c.x, c.y + e.y, 0f))); float tall = hi.z - lo.z, wide = e.x * Mathf.Abs(t.lossyScale.x); int k = i * 8;
                    people[k] = lo.x; people[k + 1] = lo.y; people[k + 2] = lo.z; people[k + 3] = lying.Contains(r.GetInstanceID()) ? 0.3f : Mathf.Min(wide, 9f); people[k + 4] = tall; people[k + 5] = tall > 0.1f ? (hi.y - lo.y) / tall : 0f; people[k + 6] = wide; /* the last number also tells the add-on who leaves which prints: riders none, machines deep ones, birds claws */ people[k + 7] = stars.TryGetValue(r.GetInstanceID(), out int star) ? -2f - star : shining.Contains(r.GetInstanceID()) ? -2f : raised.Contains(r.gameObject) && !plain.Contains(r.GetInstanceID()) ? -1f : crowd.Signs.Contains(r.GetInstanceID()) ? -.25f : seats.ContainsKey(r.GetInstanceID()) ? 24.7f : e.y > Tallest ? 24.5f : mounts.Contains(r.GetInstanceID()) ? 24.1f : Mathf.Min(tall, 24f); if (star > 0) people[k + 3] = raised.Contains(r.gameObject) ? 1f : .06f;      // one alone is strong, a whole ring of them is not, and in the ring the game draws each of them twice. The drawings have empty edges: 32 wide, the person about 18
                }
                Trace();
                if (world.Parts != null) foreach (var (at, open) in world.Parts.Open) if (n < 32) { int k = n++ * 8; people[k] = at.x - world.Ox; people[k + 1] = world.Oy - at.y + 6f; people[k + 2] = at.z + 20f; people[k + 3] = open * 0.55f; people[k + 4] = people[k + 5] = 0f; people[k + 6] = -9f; people[k + 7] = -4f; }      // a warm light just inside an open door, which also falls on the snow in front of it
                foreach (var (at, wide) in aloft) if (n < 32) { int k = n++ * 8; people[k] = at.x - tx; people[k + 1] = at.y - ty; people[k + 2] = at.z; people[k + 3] = Mathf.Min(wide, 9f); people[k + 4] = people[k + 5] = people[k + 6] = 0f; people[k + 7] = .01f; }      // their shadow stays on the ground below them
                SendCircles();
                if (world.Parts != null) { int hide = world.Parts.Look(OnMap); if (hide >= 0) fx.SetParts(hide); if (world.Parts.HasMovers) { var moves = world.Parts.Moves(OnMap, q => new Vector2(q.x - world.Ox, world.Oy - q.y), OnMap(player.transform.position), out int moving); fx.Move(moves, moving); } }
                if (world.Castle != null) { if (world.Parts == null) fx.SetParts(0); world.Castle.Hand(fx, q => new Vector2(q.x - world.Ox, world.Oy - q.y)); }      // no table of parts: then every section is there
                var toPicture = GL.GetGPUProjectionMatrix(cam.projectionMatrix, true) * view * place;
                fx.BeginWorld(cam, toPicture, Back(eye), fxFocus, people, n);
            }
            catch (Exception e) { WorldFailed(e); }
        }

        void DrawFx(UCamera cam)
        {
            try
            {
                GetFx()?.Draw(cam.targetTexture, fxNear, fxFar, fxFocus);
            }
            catch (Exception e) { fx = null; Plugin.L.LogError("picture effects: " + e); }
        }

        /// <summary>The game draws the map at 320x180. Give it more pixels while tilted, and restore it afterwards.</summary>
        void SetResolution(bool big)
        {
            if (!big)
            {
                fx?.StopWorld();
                foreach (var e in enlarged.Values) if (e.rt != null) Resize(e.rt, e.w, e.h);
                foreach (var e in soft.Values) if (e.rt != null) { Resize(e.rt, e.w, e.h); e.rt.filterMode = e.f; } soft.Clear();
                enlarged.Clear(); return;
            }
            int k = Mathf.Clamp(Plugin.ResolutionScale.Value, 1, 12);
            var cams = UCamera.allCameras;
            for (int i = 0; i < cams.Length; i++)
            {
                if (cams[i] == null || !Wanted(cams[i])) continue;
                var rt = cams[i].targetTexture;
                if (rt == null || (cams[i].name == "CameraTileMap" && rt.name != MapPicture)) continue;         // while a fight begins, the camera has another picture for a moment
                int id = rt.GetInstanceID(); if (!enlarged.TryGetValue(id, out var was)) { if (rt.width > 640) continue; was = (rt, rt.width, rt.height); enlarged[id] = was; }
                if (rt.width == was.w * k) continue;
                Plugin.L.LogInfo($"Map picture for '{cams[i].name}': {rt.width}x{rt.height} -> {was.w * k}x{was.h * k}");
                Resize(rt, was.w * k, was.h * k);
            }
        }

        static void Resize(RenderTexture rt, int w, int h) { rt.Release(); rt.width = w; rt.height = h; rt.Create(); }

        // ---- block -----------------------------------------------------------------------------
        void ToggleBlock()
        {
            if (block != null) { UObject.Destroy(block); block = null; Plugin.L.LogInfo("Block removed."); return; }
            if (player == null || playerSprite == null) { Plugin.L.LogInfo("No player on a map yet, so there is nowhere to put the block."); return; }

            FindFieldMain();
            float s = Tile * Plugin.BlockTiles.Value;
            var standard = Shader.Find("Standard");
            var shader = standard != null ? standard : Shader.Find("Sprites/Default");

            block = new GameObject("FF6TwoDHD_Block");
            block.layer = playerSprite.gameObject.layer;
            blockWorld = player.transform.position + new Vector3(Tile + s * 0.5f, -Tile * 0.5f, 0f);
            PlaceBlock(tilt && Rebuilt);
            block.AddComponent<MeshFilter>().sharedMesh = BuildBlock(s);
            var r = block.AddComponent<MeshRenderer>();
            r.sharedMaterial = new Material(shader);
            r.sortingLayerID = playerSprite.sortingLayerID; r.sortingOrder = playerSprite.sortingOrder;
            Plugin.L.LogInfo($"Block at map position {blockWorld}, drawn at {block.transform.position}, shader '{shader.name}' (Standard available: {standard != null}).");
        }

        /// <summary>The game keeps its drawing camera still and slides the map past it, so the block has to slide too.</summary>
        void PlaceBlock(bool land)
        {
            if (block == null || fieldMain == null) return;
            var o = fieldMain.transform.position;
            block.transform.localScale = new Vector3(1f, 1f, land ? 1f : 1f / Flatten);   // undo the layer squash, so height is true
            block.transform.position = new Vector3(blockWorld.x - o.x, blockWorld.y - o.y, land ? GroundZ - 0.5f : 130f);
        }

        void FindFieldMain()
        {
            if (fieldMain != null) return;
            var cc = UObject.FindObjectOfType<CommonCamera>(); fieldMain = cc != null ? cc.CameraFieldMain : null;
        }

        /// <summary>A box standing on the ground plane (height is -Z, toward the camera) with shading baked into its colours.</summary>
        static Mesh BuildBlock(float s)
        {
            float h = s * 0.5f;
            Vector3 P(float x, float y, float z) => new Vector3(x * h, y * h, -z * s);
            var v = new List<Vector3>(); var c = new List<Color>(); var n = new List<Vector3>(); var tri = new List<int>();
            var light = new Vector3(-0.5f, -0.45f, -0.75f).normalized;
            void Quad(Vector3 a, Vector3 b, Vector3 d, Vector3 e, Vector3 normal, Color col, bool shade)
            {
                int i = v.Count; v.Add(a); v.Add(b); v.Add(d); v.Add(e);
                float k = shade ? 0.35f + 0.65f * Mathf.Max(0f, Vector3.Dot(normal, light)) : 1f;
                var cc = new Color(col.r * k, col.g * k, col.b * k, col.a);
                for (int j = 0; j < 4; j++) { c.Add(cc); n.Add(normal); }
                tri.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 });
            }
            var stone = new Color(0.95f, 0.72f, 0.45f, 1f);
            // Drawn back to front, because sprite shaders do not write depth.
            Quad(P(-1, -1, 0), P(1.9f, -0.4f, 0), P(1.9f, 1.6f, 0), P(-1, 1, 0), Vector3.back, new Color(0, 0, 0, 0.45f), false);
            Quad(P(1, 1, 0), P(1, 1, 1), P(-1, 1, 1), P(-1, 1, 0), Vector3.up, stone, true);
            Quad(P(-1, 1, 0), P(-1, 1, 1), P(-1, -1, 1), P(-1, -1, 0), Vector3.left, stone, true);
            Quad(P(1, -1, 0), P(1, -1, 1), P(1, 1, 1), P(1, 1, 0), Vector3.right, stone, true);
            Quad(P(-1, -1, 0), P(-1, -1, 1), P(1, -1, 1), P(1, -1, 0), Vector3.down, stone, true);
            Quad(P(-1, -1, 1), P(-1, 1, 1), P(1, 1, 1), P(1, -1, 1), Vector3.back, stone, true);
            var m = new Mesh { name = "FF6TwoDHD_Block" };
            m.vertices = v.ToArray(); m.colors = c.ToArray(); m.normals = n.ToArray(); m.triangles = tri.ToArray();
            m.RecalculateBounds();
            return m;
        }

        // ---- reporting -------------------------------------------------------------------------
        void Capture()
        {
            Directory.CreateDirectory(Plugin.CaptureDir.Value);
            var f = Path.Combine(Plugin.CaptureDir.Value, DateTime.Now.ToString("yyyyMMdd_HHmmss") + ".png");
            ScreenCapture.CaptureScreenshot(f);
            Plugin.L.LogInfo("Screenshot: " + f);
        }

        // ---- film ------------------------------------------------------------------------------
        static string Values(Material m)
        {
            if (m == null) return "none"; var sh = m.shader; var t = ""; for (int i = 0; i < sh.GetPropertyCount(); i++) { var n = sh.GetPropertyName(i); var k = sh.GetPropertyType(i).ToString(); t += k == "Color" ? $" {n} {m.GetColor(n)}" : k == "Float" || k == "Range" ? $" {n} {m.GetFloat(n):0.###}" : ""; }
            return t + " words " + string.Join(",", m.shaderKeywords);
        }

        /// <summary>F10: every single frame of the next seconds, small and unpacked, to find things that last only a frame or two. tools/film.py reads it.</summary>
        FileStream film; int filmLeft; RenderTexture filmBig, filmSmall; Texture2D filmTex; const int FilmW = 480, FilmH = 270;
        void StartFilm()
        {
            if (film != null) { StopFilm(); return; }
            Directory.CreateDirectory(Plugin.CaptureDir.Value); var f = Path.Combine(Plugin.CaptureDir.Value, "film_" + DateTime.Now.ToString("HHmmss") + ".raw");
            film = File.Create(f); film.Write(BitConverter.GetBytes(FilmW), 0, 4); film.Write(BitConverter.GetBytes(FilmH), 0, 4); filmLeft = 720; Plugin.L.LogInfo("Filming: " + f);
            trace = new StreamWriter(f + ".csv"); trace.WriteLine("frame,time,who,name,drawing,picture,x,y,z,drawnx,drawny,pose,sign,east,north,up,shownx,showny,shownz"); Steps.Tell = s => trace?.WriteLine(s);
        }

        StreamWriter trace;
        /// <summary>While a film runs: where the game has everybody in this picture, and where they are drawn.</summary>
        void Trace()
        {
            if (trace == null || world == null || !world.Ready || fieldMain == null) return; var o = fieldMain.transform.position; var c = System.Globalization.CultureInfo.InvariantCulture;
            foreach (var (t, p, shadow, root, r) in placing)
            {
                if (shadow || Mathf.Abs(p.x) > 200f || Mathf.Abs(p.y) > 130f) continue; var q = root == null ? p + o : root.position; var m = OnMap(q); var d = OnMap(p + o); var s = OnMap(t.position + o); var a = root == null ? default : InAir(root); string pose = ""; try { pose = root == null ? "" : root.GetComponent<Last.Entity.Field.FieldEntity>().GetCurrentAnimKey(); } catch { }
                trace.WriteLine(string.Format(c, "{0},{1:F3},{2:X},{3},{4},{5},{6:F2},{7:F2},{8:F1},{9:F2},{10:F2},{11},{12},{13:F2},{14:F2},{15:F2},{16:F2},{17:F2},{18:F2}", Time.frameCount, Time.unscaledTime, root == null ? 0 : root.GetInstanceID(), root == null ? "nobody" : root.gameObject.name, r.gameObject.name, r.sprite.name, m.x, m.y, q.z, d.x, d.y, pose, crowd.Signs.Contains(r.GetInstanceID()), a.east, a.north, a.up, s.x, s.y, GroundZ - t.position.z));
            }
        }

        void FilmFrame()
        {
            try
            {
                if (filmBig == null) { filmBig = new RenderTexture(Screen.width, Screen.height, 0); filmSmall = new RenderTexture(FilmW, FilmH, 0); filmTex = new Texture2D(FilmW, FilmH, TextureFormat.RGB24, false); }
                var old = RenderTexture.active; ScreenCapture.CaptureScreenshotIntoRenderTexture(filmBig); Graphics.Blit(filmBig, filmSmall);
                RenderTexture.active = filmSmall; filmTex.ReadPixels(new Rect(0, 0, FilmW, FilmH), 0, 0, false); RenderTexture.active = old;
                byte[] raw = filmTex.GetRawTextureData(); film.Write(BitConverter.GetBytes(Time.unscaledTime), 0, 4); film.Write(raw, 0, FilmW * FilmH * 3);
                if (--filmLeft <= 0) StopFilm();
            }
            catch (Exception e) { Plugin.L.LogError("film: " + e); StopFilm(); }
        }

        void StopFilm() { film?.Dispose(); film = null; Steps.Tell = null; trace?.Dispose(); trace = null; Plugin.L.LogInfo("Film finished."); }

        void Report()
        {
            var b = new StringBuilder("SCENE REPORT\n");
            void Part(string name, Action a) { try { a(); } catch (Exception e) { b.AppendLine($"[{name} failed: {e.GetType().Name} {e.Message}]"); } }

            Part("screen", () => b.AppendLine($"screen {Screen.width}x{Screen.height}; colour space {QualitySettings.activeColorSpace}; camera hooks {hooked}, calls {preCalls}"));
            Part("time", () => Cost.Report(b)); Part("footprints", () => b.AppendLine(fx.PrintTime())); Part("people", () => b.AppendLine(crowd.Report() + $"\n  coloured sheets {sheets.Count}"));
            Part("pipeline", () => { var rp = UnityEngine.Rendering.GraphicsSettings.renderPipelineAsset; b.AppendLine("pipeline: " + (rp == null ? "built-in" : rp.name)); });
            Part("cameras", () =>
            {
                var cams = UCamera.allCameras;
                for (int i = 0; i < cams.Length; i++)
                {
                    var cam = cams[i]; if (cam == null) continue;
                    var rt = cam.targetTexture;
                    b.AppendLine($"cam '{cam.name}' depth {cam.depth} ortho {cam.orthographic} size {cam.orthographicSize} mask 0x{cam.cullingMask:X} pos {cam.transform.position} rt {(rt == null ? "screen" : rt.name + " " + rt.width + "x" + rt.height)} tilts {(playerSprite != null && Wanted(cam))}");
                }
            });
            Part("common camera", () => { var cc = UObject.FindObjectOfType<CommonCamera>(); if (cc != null && cc.CameraFieldMain != null) b.AppendLine($"CameraFieldMain is '{cc.CameraFieldMain.name}'"); });
            Part("player", () => { if (player != null) b.AppendLine($"player pos {player.transform.position}"); });
            Part("height", () => { if (player == null || world == null || !world.Ready) return; var q = player.transform.position; float x = q.x - world.Sx + world.W * 0.5f, y = world.H * 0.5f - q.y + world.Sy; b.AppendLine($"on the 3D map at {x:F1},{y:F1}, tile {(int)MathF.Floor(x / 16f)},{(int)MathF.Floor(y / 16f)}, {(q.z < UpperZ || world.TryUpper ? "upper" : "ground")} level, height and north {HeightOf(player.transform, playerSprite != null ? playerSprite.transform.position : q)}, camera {lift:F1} {liftNorth:F1}, camera follows {(leadRoot == null ? "nobody" : leadMine ? "the player" : leadRoot.name)}, table {(world.Land != null)}"); });
            Part("castle", () => { if (world != null && world.Castle != null) b.AppendLine(world.Castle.Report(OnMap)); }); Part("parts", () => { if (world != null && world.Ready && world.Parts != null) b.AppendLine($"parts: field at {(fieldMain == null ? Vector3.zero : fieldMain.transform.position)} " + world.Parts.Report(OnMap)); }); Part("memory", () => { if (fieldMap != null && fieldMap.fieldController != null) b.AppendLine(Memory.Report(fieldMap.fieldController.filterManager)); });
            Part("march", () => march?.Report(b));
            Part("scene", () => { if (stage != null) stage.Report(b, Vector3.zero); });
            Part("sprite", () => { if (playerSprite != null) b.AppendLine($"player sprite size {playerSprite.bounds.size} layer {playerSprite.gameObject.layer} sorting '{playerSprite.sortingLayerName}' {playerSprite.sortingOrder} shader '{playerSprite.sharedMaterial.shader.name}'"); });
            Part("standing", () =>
            {
                if (playerSprite == null) return; var q = playerSprite.sprite; var t = playerSprite.transform;
                b.AppendLine($"sprite '{q.name}' rect {q.rect} pivot {q.pivot} units {q.pixelsPerUnit} parent '{(t.parent == null ? "none" : t.parent.name)}' scale {t.localScale}; footprints {(prints == null ? -1 : prints.Count)}"); Overworld.Report(b, t);
            });
            Part("battle", () =>
            {
                b.AppendLine("fight: " + battle.Status);
                foreach (var c in UObject.FindObjectsOfType<Last.Battle.BattleBackgroundController>())
                {
                    var q = c.originalRenderTexture; var m = c.GetMaterial(); var so = c.GetSpriteObj(); b.AppendLine($"battle picture '{Where(c.transform)}' texture {(q == null ? "none" : $"'{q.name}' {q.width}x{q.height} {q.format}")} material '{(m == null ? "none" : m.name + "' shader '" + m.shader.name + "' shows '" + (m.mainTexture == null ? "nothing" : m.mainTexture.name + " " + m.mainTexture.width + "x" + m.mainTexture.height))}' sprite object '{(so == null ? "none" : Where(so.transform))}'");
                    foreach (var r in c.GetComponentsInChildren<Renderer>(true)) b.AppendLine($"  part '{Where(r.transform)}' {r.GetIl2CppType().Name} on {r.enabled && r.gameObject.activeInHierarchy} layer {r.gameObject.layer} middle {r.bounds.center} size {r.bounds.size} shader '{(r.sharedMaterial == null ? "none" : r.sharedMaterial.shader.name)}' queue {(r.sharedMaterial == null ? 0 : r.sharedMaterial.renderQueue)} order {r.sortingOrder}");
                }
                foreach (var e in UObject.FindObjectsOfType<Last.Battle.EntityMeshRenderer>())
                { var r = e.MeshRenderer; if (r == null) continue; b.AppendLine($"  fighter '{Where(e.transform)}' player {e.IsPlayer} on {r.enabled} layer {r.gameObject.layer} middle {r.bounds.center} size {r.bounds.size} drawing '{(e.Sprite == null ? "none" : e.Sprite.name + "' " + e.Sprite.rect)} shader '{(r.sharedMaterial == null ? "none" : r.sharedMaterial.shader.name)}' queue {(r.sharedMaterial == null ? 0 : r.sharedMaterial.renderQueue)} values {Values(r.sharedMaterial)}"); }
                foreach (var c in UCamera.allCameras) b.AppendLine($"  camera '{Where(c.transform)}' at {c.transform.position} size {c.orthographicSize} mask 0x{c.cullingMask:X} depth {c.depth} clear {c.clearFlags} {c.backgroundColor} rect {c.rect} aspect {c.aspect} near {c.nearClipPlane} far {c.farClipPlane} picture {(c.targetTexture == null ? "screen" : c.targetTexture.name + " " + c.targetTexture.width + "x" + c.targetTexture.height + " " + c.targetTexture.format)}");
            });
            Part("near", () =>
            {
                if (player == null) return; var q = player.transform.position;
                foreach (var (t, shadow, root, r) in crowd.All)
                {
                    if (t == null || shadow || !Seen(r)) continue; var p = t.position; if (Mathf.Abs(p.x) > 170f || Mathf.Abs(p.y) > 130f) continue;
                    string path = r.gameObject.name; int n = 0; for (var u = t.parent; u != null && n < 5; u = u.parent, n++) path = u.gameObject.name + "/" + path;
                    b.AppendLine($"  in the picture: '{path}' picture '{r.sprite.name}' of '{(r.sprite.texture == null ? "" : r.sprite.texture.name)}' {r.sprite.rect.width:F0}x{r.sprite.rect.height:F0} pivot {r.sprite.pivot.x:F0},{r.sprite.pivot.y:F0} at {p.x - q.x:F1},{p.y - q.y:F1},{p.z:F1} belongs to '{(root == null ? "nobody" : root.gameObject.name)}' at {(root == null ? default : root.position - q)} layer {r.gameObject.layer}");
                }
            });
            Part("renderers", () =>
            {
                var seen = new Dictionary<string, (int n, string eg)>();
                var all = UObject.FindObjectsOfType<Renderer>();
                for (int i = 0; i < all.Length; i++)
                {
                    var r = all[i]; if (r == null) continue;
                    var m = r.sharedMaterial;
                    var k = $"{r.GetIl2CppType().Name} layer {r.gameObject.layer} sorting '{r.sortingLayerName}' shader '{(m == null ? "none" : m.shader.name)}'";
                    seen.TryGetValue(k, out var v);
                    seen[k] = (v.n + 1, v.eg ?? $"'{r.name}' pos {r.transform.position} size {r.bounds.size} order {r.sortingOrder}");
                }
                foreach (var e in seen.OrderByDescending(x => x.Value.n).Take(25)) b.AppendLine($"  {e.Value.n,4} x {e.Key} e.g. {e.Value.eg}");
            });
            Part("lit drawings", () =>
            {
                b.AppendLine($"save points: {savePoints.Count} {string.Join(" ", savePoints.ConvertAll(q => OnMap(q.at + (fieldMain == null ? Vector3.zero : fieldMain.transform.position)).ToString()))} circle {circles[0]:F0},{circles[1]:F0},{circles[2]:F0}");
                b.AppendLine($"lit drawings: {nearby.Count}"); foreach (var (far, r) in nearby) if (r != null && r.sprite != null) { var m = OnMap(r.transform.position + (fieldMain == null ? Vector3.zero : fieldMain.transform.position)); b.AppendLine($"  lit '{r.gameObject.name}' picture '{r.sprite.name}' at {m.x:F0},{m.y:F0} sign {crowd.Signs.Contains(r.GetInstanceID())} spark {Sparkles(r)} star {stars.ContainsKey(r.GetInstanceID())} shining {shining.Contains(r.GetInstanceID())} clear {r.color.a:F2} scale {r.transform.lossyScale.x:F2} shader '{(r.sharedMaterial == null || r.sharedMaterial.shader == null ? "none" : r.sharedMaterial.shader.name)}'"); }
                foreach (var (t, shadow, root, r) in crowd.All) if (r != null && crowd.Signs.Contains(r.GetInstanceID())) { var m = OnMap(t.position + (fieldMain == null ? Vector3.zero : fieldMain.transform.position)); b.AppendLine($"  sign '{r.gameObject.name}' picture '{(r.sprite == null ? "none" : r.sprite.name)}' at {m.x:F0},{m.y:F0} seen {Seen(r)} clear {r.color.a:F2} scale {r.transform.lossyScale.x:F2}"); }
            });
            Part("smoke", () =>
            {
                b.AppendLine($"smoke: {crowd.Puffs.Count} puffs, table {(world == null || world.Smoke == null ? 0 : world.Smoke.Count)}, softened pictures {soft.Count}"); if (fieldMain == null || world == null) return; var o = fieldMain.transform.position;
                if (Plugin.CaptureDir.Value != "") foreach (var t in crowd.Puffs) if (t != null && Mathf.Abs(t.position.x - fieldMain.transform.position.x) < 200f && Mathf.Abs(t.position.y - fieldMain.transform.position.y) < 160f)
                {
                    var from = t.GetComponent<MeshRenderer>().sharedMaterial.mainTexture.TryCast<RenderTexture>(); if (from == null) continue; var to = new Texture2D(from.width, from.height, TextureFormat.RGBA32, false); var was = RenderTexture.active; RenderTexture.active = from; to.ReadPixels(new Rect(0, 0, from.width, from.height), 0, 0, false); RenderTexture.active = was;
                    byte[] raw = to.GetRawTextureData(); Directory.CreateDirectory(Plugin.CaptureDir.Value); File.WriteAllBytes(Path.Combine(Plugin.CaptureDir.Value, $"puff_{from.width}x{from.height}_{from.format}_{t.GetInstanceID():X}.raw"), raw); UObject.Destroy(to); b.AppendLine($"  picture of a puff saved: {from.width}x{from.height} {from.format} filter {from.filterMode} shader '{t.GetComponent<MeshRenderer>().sharedMaterial.shader.name}'");
                }
                foreach (var t in crowd.Puffs) if (t != null) { var m = t.GetComponent<MeshRenderer>(); var x = m.sharedMaterial.mainTexture; b.AppendLine($"  puff at {t.position.x + o.x - world.Sx + world.W * 0.5f:F0},{world.H * 0.5f - t.position.y - o.y + world.Sy:F0} z {t.position.z:F0} size {m.bounds.size} middle {m.bounds.center - t.position} picture {(x == null ? "none" : x.width + "x" + x.height)} seen {m.enabled && t.gameObject.activeInHierarchy} colour {(m.sharedMaterial.HasProperty("_Color") ? m.sharedMaterial.color.ToString() : "-")}"); }
            });
            Part("shaders", () =>
            {
                var names = new SortedSet<string>();
                var all = Resources.FindObjectsOfTypeAll(Il2CppInterop.Runtime.Il2CppType.Of<Shader>());
                for (int i = 0; i < all.Length; i++) if (all[i] != null) names.Add(all[i].name);
                b.AppendLine("shaders: " + string.Join(", ", names));
            });
            Part("lookups", () => { foreach (var n in new[] { "Standard", "Sprites/Default", "Sprites/Diffuse", "Unlit/Texture", "Unlit/Color", "Mobile/Diffuse" }) b.AppendLine($"  find '{n}': {Shader.Find(n) != null}"); });
            Plugin.L.LogInfo(b.ToString());
        }
    }
}
