using System;
using System.IO;

namespace FF6TwoDHD
{
    /// <summary>
    /// How high people stand on a rebuilt map. The game itself is flat, so this only moves the picture. Written by target/town_heights.py.
    /// A second table can say how far to the north somebody stands: the original draws a lower floor further down the picture, where a real one lies right below the wall.
    /// x and y are places on the original map, 16 to a tile, counted from its top left corner. "Upper" is the game's second level, for example on a bridge.
    /// </summary>
    public sealed class Heights
    {
        readonly int w, h; readonly short[] z, n;
        Heights(int w, int h, short[] z, short[] n) { this.w = w; this.h = h; this.z = z; this.n = n; }

        /// <summary>Null when the map has no height table: then everything is flat.</summary>
        public static Heights Load(string file)
        {
            if (!File.Exists(file)) return null;
            var b = File.ReadAllBytes(file);
            if (b.Length < 12 || b[0] != 'F' || b[1] != '6' || b[2] != 'H' || (b[3] != '1' && b[3] != '2')) throw new InvalidDataException(file + " is not a height table");
            int w = BitConverter.ToInt32(b, 4), h = BitConverter.ToInt32(b, 8), tables = b[3] - '0';
            if (w < 1 || h < 1 || w > 1024 || h > 1024 || b.Length != 12 + 2 * w * h * 16 * 2 * tables) throw new InvalidDataException(file + " has the wrong size");
            var z = new short[2 * w * h * 16]; Buffer.BlockCopy(b, 12, z, 0, z.Length * 2); short[] n = null;
            if (tables == 2) { n = new short[z.Length]; Buffer.BlockCopy(b, 12 + z.Length * 2, n, 0, n.Length * 2); }
            return new Heights(w, h, z, n);
        }

        float Column(short[] z, int c, float y, bool upper)
        {
            if (z == null) return 0f;
            c = Math.Clamp(c, 0, w - 1); int row = Math.Clamp((int)MathF.Floor(y / 16f), 0, h - 1); float v = Math.Clamp(y - row * 16 - 0.5f, 0f, 15f);
            int i = (int)v, at = ((upper ? w : 0) + c) * h * 16 + row * 16 + i; float a = z[at], b = i < 15 ? z[at + 1] : a;
            return (a + (b - a) * (v - i)) * 0.01f;
        }

        /// <summary>How high somebody stands there, and how far to the north of where the game has them.</summary>
        public (float up, float north) At(float x, float y, bool upper)
        {
            if (float.IsNaN(x) || float.IsNaN(y)) return default;
            int c = (int)MathF.Floor(x / 16f); float off = (x - c * 16 - 8f) / 16f, here = Column(z, c, y, upper), north = Column(n, c, y, upper);        // off: how far from the middle of the tile, -0.5 to 0.5
            if (MathF.Abs(off) < 0.001f) return (here, north);
            int next = c + (off < 0f ? -1 : 1); float there = Column(z, next, y, upper); if (MathF.Abs(there - here) < 0.01f) return (here, north);
            // From the side people take one quick step up, close to the lower tile. So the feet are up before they reach the edge, and never slide through it.
            float fromLow = here < there ? MathF.Abs(off) : 1f - MathF.Abs(off), t = Math.Clamp(fromLow / 0.3f, 0f, 1f); t = t * t * (3f - 2f * t);
            float over = Column(n, next, y, upper), low = MathF.Min(here, there), high = MathF.Max(here, there), a = here < there ? north : over, b = here < there ? over : north; return (low + (high - low) * t, a + (b - a) * t);
        }
    }
}
