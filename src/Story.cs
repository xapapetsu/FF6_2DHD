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

        /// <summary>Does the sun shine on this map now? In maps.txt a line may end with "| day" and marks: it is day once all of them are set, and as long as none with a ! in front is.</summary>
        public static bool Day(string folder, int mapId)
        {
            var wish = Plugin.TimeOfDay.Value.Trim().ToLowerInvariant(); var list = Path.Combine(folder, "maps.txt"); if (!File.Exists(list)) return false;
            foreach (var line in File.ReadAllLines(list))
            {
                int bar = line.IndexOf('|'), eq = line.IndexOf('='); if (bar < 0 || eq < 0 || line.Substring(0, eq).Trim() != mapId.ToString()) continue;
                var words = line.Substring(bar + 1).Split((char[])null, StringSplitOptions.RemoveEmptyEntries); if (words.Length == 0 || words[0] != "day") return false;
                if (wish == "day") return true; if (wish == "night") return false;
                for (int i = 1; i < words.Length; i++) { bool not = words[i][0] == '!'; if (Mark(not ? words[i].Substring(1) : words[i], out _, out _) == not) return false; }
                return true;
            }
            return false;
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
