using System;
using System.IO;
using Last.Interpreter;

namespace FF6TwoDHD
{
    /// <summary>The game keeps marks for what has already happened in the story. Some places look different later on, although the map stays the same.</summary>
    static class Story
    {
        /// <summary>Is this mark set? A mark is written as its set and its number, for example 2:41.</summary>
        static bool Mark(string mark, out DataStorage.Category set, out int number)
        {
            var p = mark.Split(':'); set = default; number = 0; if (p.Length != 2 || !int.TryParse(p[0], out int k) || k < 1 || k > 4 || !int.TryParse(p[1], out number)) throw new FormatException($"'{mark}' is not a mark of the story");
            set = (DataStorage.Category)(k - 1); var all = DataStorage.Instance; return all != null && all.Get(set, number) != 0;
        }

        public static bool Has(string mark) => Mark(mark, out _, out _);

        /// <summary>Is this the part of the story a 3D place was built for? "| only !1:13" in maps.txt: as long as mark 1:13 is not set. Without such a rule it always is.</summary>
        public static bool Now(string[] line)
        {
            for (int r = 1; r < line.Length; r++) { var words = line[r].Split((char[])null, StringSplitOptions.RemoveEmptyEntries); if (words.Length == 0 || words[0] != "only") continue; for (int i = 1; i < words.Length; i++) { bool not = words[i][0] == '!'; if (Has(not ? words[i].Substring(1) : words[i]) == not) return false; } }
            return true;
        }

        /// <summary>What light a map has now: 0 = as it was built, 1 = day, 2 = a dull and foggy day, 3 = deep under the sand, where no light comes in and every flame burns low. In maps.txt a line may end with rules such as "| day 1:14 | gloom 2:41" or "| gloom | buried !2:80". A rule holds once all its marks are set, and as long as none with a ! in front is; the last rule that holds counts.</summary>
        public static int Light(string folder, int mapId)
        {
            var wish = Plugin.TimeOfDay.Value.Trim().ToLowerInvariant(); var parts = wish == "night" ? null : Terrain.LineFor(folder, mapId); int light = 0; if (parts == null) return 0;
            for (int r = 1; r < parts.Length; r++)
            {
                var words = parts[r].Split((char[])null, StringSplitOptions.RemoveEmptyEntries); if (words.Length == 0 || View.Knows(words[0])) continue;
                int kind = words[0] == "day" ? 1 : words[0] == "gloom" ? 2 : words[0] == "buried" ? 3 : throw new FormatException($"'{words[0]}' is not a kind of light"); bool holds = wish == words[0];
                if (wish != "day" && wish != "gloom") { holds = true; for (int i = 1; i < words.Length; i++) { bool not = words[i][0] == '!'; if (Mark(not ? words[i].Substring(1) : words[i], out _, out _) == not) holds = false; } }
                if (holds) light = kind;
            }
            return light;
        }

        /// <summary>A test help: set marks, for example "1:64=1 2:41=0".</summary>
        public static void Set(string marks)
        {
            foreach (var word in marks.Split((char[])null, StringSplitOptions.RemoveEmptyEntries))
            {
                var p = word.Split('='); bool was = Mark(p[0], out var set, out int number); int now = p.Length > 1 && p[1] == "0" ? 0 : 1; DataStorage.Instance?.Set(set, number, now); Plugin.L.LogInfo($"Mark {p[0]} of the story: {(was ? 1 : 0)} before, {now} now.");
            }
        }
    }
}
