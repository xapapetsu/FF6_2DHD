using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;

namespace FF6TwoDHD
{
    [BepInPlugin("ff6.twodhd.test", "FF6 2D-HD test", "0.30.0")]
    public class Plugin : BasePlugin
    {
        internal static ManualLogSource L;
        internal static ConfigFile Cfg;
        internal static ConfigEntry<float> Tilt, Fov, BlockTiles, Zoom, LandTilt, LandZoom, SpriteLift, FeetBelow, FeetSouth, LeanBack, PrintSeconds, Sharp, Blur, BlurRange, Haze, HazeLength, Glow, GlowFrom, Vignette, Brightness;
        internal static ConfigEntry<int> ResolutionScale;
        internal static ConfigEntry<string> Cameras, CaptureDir, TerrainDir, TryMap, TryAt, PutAt, GoTo, Fight, Marks, TimeOfDay, HazeColour, Tint; internal static ConfigEntry<bool> SlowPeople, TwoDHD;

        public override void Load()
        {
            L = Log; Cfg = Config;
            TwoDHD = Config.Bind("View", "TwoDHD", true, "true: 2D-HD. false: the game's own flat picture. The game's setting Graphic Display (Configuration in its main menu) and F6 change this, too.");
            Tilt = Config.Bind("View", "TiltDegrees", 30f, "How far the camera leans back from straight overhead.");
            Fov = Config.Bind("View", "FieldOfView", 20f, "Perspective strength. Lower is flatter.");
            Zoom = Config.Bind("View", "Zoom", 1.35f, "Moves closer, which hides the edge of the strip of map the game draws.");
            ResolutionScale = Config.Bind("View", "ResolutionScale", 6, "Map picture size while tilted, as a multiple of the original 320x180.");
            LandTilt = Config.Bind("Landscape", "TiltDegrees", 45f, "Camera lean on maps that have a 3D landscape.");
            LandZoom = Config.Bind("Landscape", "Zoom", 1.15f, "Zoom on maps that have a 3D landscape.");
            SpriteLift = Config.Bind("Characters", "TowardCamera", 1.5f, "Small nudge toward the camera, so feet do not flicker against the ground.");
            FeetBelow = Config.Bind("Characters", "FeetBelow", 0f, "Raises characters off the ground, in original pixels.");
            LeanBack = Config.Bind("Characters", "LeanBack", 20f, "Degrees characters lean back from upright. Reduces slanting near the edges of the screen.");
            FeetSouth = Config.Bind("Characters", "FeetSouth", 0f, "Moves characters south of the spot where the game puts their feet.");
            PrintSeconds = Config.Bind("Footprints", "Seconds", 90f, "How long footprints stay before the snow fills them in. 0 turns them off.");
            TerrainDir = Config.Bind("Landscape", "Folder", System.IO.Path.Combine(Paths.PluginPath, "FF6TwoDHD", "maps"), "Where the built landscapes are.");
            TimeOfDay = Config.Bind("Landscape", "TimeOfDay", "story", "story: places such as the town of Narshe are shown by night, by day or on a dull and foggy day, as it fits the story. night, day or gloom: always like that.");
            Cameras = Config.Bind("View", "Cameras", "auto", "auto, or a comma separated list of camera object names to tilt.");
            BlockTiles = Config.Bind("Block", "SizeInTiles", 2f, "Size of the test block, in map tiles.");
            TryMap = Config.Bind("Debug", "TryMap", "", "For testing: draw this rebuilt map (for example Map_30011_2) on whatever map the player is on. Empty is normal.");
            SlowPeople = Config.Bind("Debug", "SlowPeople", false, "Only for comparing: look for new people four times a second, as before 0.8.1. They flash when they appear.");
            TryAt = Config.Bind("Debug", "TryAt", "15,14", "For testing with TryMap: the tile of that map where the player starts. Add \",upper\" to stand on the upper level, for example on a bridge.");
            PutAt = Config.Bind("Debug", "PutAt", "", "For testing: F5 puts the player on this tile of the map they are on, for example 48,30 or 49,37,upper. Walls and stairs then work as always. Do not save the game after it. Empty is normal.");
            GoTo = Config.Bind("Debug", "GoTo", "", "For testing: F5 takes the player to this map and entrance, the way a door does, for example 8,1 for the inn of Narshe. A third part names a scene of that map: the next F5 there starts it. The game may save by itself on the way. Empty is normal.");
            Fight = Config.Bind("Debug", "Fight", "", "For testing: F5 starts this fight (a number from the game's own list of monster parties). Empty is normal.");
            Marks = Config.Bind("Debug", "Marks", "", "For testing: F5 sets these marks of the story, for example 1:64=1 2:41=0. Do not save the game after it. Empty is normal.");
            CaptureDir = Config.Bind("Debug", "CaptureFolder", System.IO.Path.Combine(Paths.PluginPath, "FF6TwoDHD", "captures"), "Where F9 screenshots go.");
            Blur = Config.Bind("Picture", "Blur", 9f, "Largest blur, in pixels of a 1080-line picture. 0 turns it off.");
            Sharp = Config.Bind("Picture", "SharpDistance", 50f, "How far in front of and behind the player stays sharp, in original pixels.");
            BlurRange = Config.Bind("Picture", "BlurDistance", 60f, "How much further away the blur is at its strongest.");
            Haze = Config.Bind("Picture", "Haze", 0.55f, "Thickest the haze gets in the distance, 0 to 1.");
            HazeLength = Config.Bind("Picture", "HazeDistance", 90f, "How far away the haze builds up. Lower is thicker.");
            HazeColour = Config.Bind("Picture", "HazeColour", "0.16,0.22,0.36", "Red, green, blue, each 0 to 1.");
            Glow = Config.Bind("Picture", "Glow", 0.4f, "Soft glow around bright things.");
            GlowFrom = Config.Bind("Picture", "GlowFrom", 0.8f, "Brightness where the glow starts, 0 to 1.");
            Vignette = Config.Bind("Picture", "DarkEdges", 0.7f, "How dark the corners get, 0 to 1.");
            Brightness = Config.Bind("Picture", "Brightness", 0.62f, "Overall brightness of the map picture.");
            Tint = Config.Bind("Picture", "Tint", "0.82,0.93,1.14", "Colour mood: red, green, blue. 1,1,1 is neutral.");
            AddComponent<TestRig>();
            L.LogInfo("Ready. F6 2D-HD, F7 block, F8 scene report, F9 screenshot, F4 picture effects, F5 reload settings.");
        }
    }
}
