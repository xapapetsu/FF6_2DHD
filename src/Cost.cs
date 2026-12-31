using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Text;

namespace FF6TwoDHD
{
    /// <summary>
    /// Where the time goes. Every job of the mod says how long it took, and for every picture that came late this keeps what the mod did just before it. The report (F8)
    /// shows it and begins again. A picture that is late although the mod did nothing long was held up by the game itself or by the graphics card.
    /// </summary>
    static class Cost
    {
        sealed class Job { public long Sum, Most, Now; public int Runs; }
        static readonly Dictionary<string, Job> jobs = new Dictionary<string, Job>(); static readonly List<string> late = new List<string>(); static readonly int[] many = new int[6]; static readonly double[] steps = { 17.5, 20, 25, 33.4, 50 };
        static long last; static int swept, dropped; static double sum, longest; const double Late = 25;
        public static string Place = "";

        static double Ms(long ticks) => ticks * 1000.0 / Stopwatch.Frequency;
        public static long Start() => Stopwatch.GetTimestamp();
        public static void Stop(string name, long from)
        {
            if (!jobs.TryGetValue(name, out var j)) jobs[name] = j = new Job(); long t = Stopwatch.GetTimestamp() - from; j.Sum += t; j.Now += t; j.Runs++; if (t > j.Most) j.Most = t;
        }

        /// <summary>Once a picture, before anything else.</summary>
        public static void Frame(float time)
        {
            long now = Stopwatch.GetTimestamp(); int sweep = GC.CollectionCount(0);
            if (last != 0)
            {
                double ms = Ms(now - last); int k = 0; while (k < steps.Length && ms > steps[k]) k++; many[k]++; sum += ms; if (ms > longest) longest = ms;
                if (ms > Late)
                {
                    if (late.Count >= 400) dropped++;
                    else { var t = $"{time:F2} s {Place}: {ms:F0} ms"; foreach (var j in jobs) if (Ms(j.Value.Now) >= 0.3) t += $", {j.Key} {Ms(j.Value.Now):F1}"; if (sweep != swept) t += ", memory swept"; late.Add(t); }
                }
            }
            foreach (var j in jobs.Values) j.Now = 0; last = now; swept = sweep;
        }

        public static void Report(StringBuilder b)
        {
            int n = 0; foreach (int m in many) n += m; if (n == 0) return; var c = System.Globalization.CultureInfo.InvariantCulture;
            b.AppendLine(string.Format(c, "time: {0} pictures, {1:F1} ms each, longest {2:F0} ms; up to 17.5 ms {3}, 20 ms {4}, 25 ms {5}, 33 ms {6}, 50 ms {7}, longer {8}", n, sum / n, longest, many[0], many[1], many[2], many[3], many[4], many[5]));
            foreach (var j in jobs) b.AppendLine(string.Format(c, "  {0}: {1} times, {2:F3} ms each, {3:F2} ms at most, {4:F3} ms a picture", j.Key, j.Value.Runs, Ms(j.Value.Sum) / Math.Max(1, j.Value.Runs), Ms(j.Value.Most), Ms(j.Value.Sum) / n));
            b.AppendLine($"  late pictures: {late.Count + dropped}"); foreach (var t in late) b.AppendLine("    " + t);
            jobs.Clear(); late.Clear(); Array.Clear(many, 0, many.Length); sum = longest = 0; dropped = 0;
        }
    }
}
