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
        readonly int w, h; readonly short[] z, n; readonly float left, top, step, first;      // the last four only for a land without end
        Heights(int w, int h, short[] z, short[] n, float left = 0f, float top = 0f, float step = 0f, float first = 0f) { this.w = w; this.h = h; this.z = z; this.n = n; this.left = left; this.top = top; this.step = step; this.first = first; }

        /// <summary>Null when the map has no height table: then everything is flat.</summary>
        public static Heights Load(string file)
        {
            if (!File.Exists(file)) return null;
            var b = File.ReadAllBytes(file); if (b.Length > 28 && b[0] == 'F' && b[1] == '6' && b[2] == 'H' && b[3] == '3') return Endless(b, file);
            if (b.Length < 12 || b[0] != 'F' || b[1] != '6' || b[2] != 'H' || (b[3] != '1' && b[3] != '2')) throw new InvalidDataException(file + " is not a height table");
            int w = BitConverter.ToInt32(b, 4), h = BitConverter.ToInt32(b, 8), tables = b[3] - '0';
            if (w < 1 || h < 1 || w > 1024 || h > 1024 || b.Length != 12 + 2 * w * h * 16 * 2 * tables) throw new InvalidDataException(file + " has the wrong size");
            var z = new short[2 * w * h * 16]; Buffer.BlockCopy(b, 12, z, 0, z.Length * 2); short[] n = null;
            if (tables == 2) { n = new short[z.Length]; Buffer.BlockCopy(b, 12 + z.Length * 2, n, 0, n.Length * 2); }
            return new Heights(w, h, z, n);
        }

        /// <summary>
        /// Open land that repeats from west to east, see target/ride_scene.py: no tiles and no steps, but a net of points and a smooth ground between them. In the file: how many points there are from west to east and
        /// from south to north, the place on the original map where the first column is and the one where north is 0, how far apart the points are, and how far north the first row is.
        /// </summary>
        static Heights Endless(byte[] b, string file)
        {
            int w = BitConverter.ToInt32(b, 4), h = BitConverter.ToInt32(b, 8); if (w < 2 || h < 2 || w > 4096 || h > 1024 || b.Length != 28 + 2 * w * h) throw new InvalidDataException(file + " has the wrong size");
            float step = BitConverter.ToSingle(b, 20); if (!(step > 0f)) throw new InvalidDataException(file + " has no distance between its points"); var z = new short[w * h]; Buffer.BlockCopy(b, 28, z, 0, z.Length * 2); return new Heights(w, h, z, null, BitConverter.ToSingle(b, 12), BitConverter.ToSingle(b, 16), step, BitConverter.ToSingle(b, 24));
        }

        float Open(float x, float y)
        {
            float u = (x - left) / step, v = Math.Clamp((top - y - first) / step, 0f, h - 1.001f); int i = (int)MathF.Floor(u), j = (int)v; u -= i; v -= j; i = (i % w + w) % w; int k = (i + 1) % w;
            float south = z[i * h + j] + (z[k * h + j] - z[i * h + j]) * u, north = z[i * h + j + 1] + (z[k * h + j + 1] - z[i * h + j + 1]) * u; return (south + (north - south) * v) * 0.01f;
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
            if (float.IsNaN(x) || float.IsNaN(y)) return default; if (step > 0f) return (Open(x, y), 0f);
            int c = (int)MathF.Floor(x / 16f); float off = (x - c * 16 - 8f) / 16f, here = Column(z, c, y, upper), north = Column(n, c, y, upper);        // off: how far from the middle of the tile, -0.5 to 0.5
            if (MathF.Abs(off) < 0.001f) return (here, north);
            int next = c + (off < 0f ? -1 : 1); float there = Column(z, next, y, upper); if (MathF.Abs(there - here) < 0.01f) return (here, north);
            // From the side people take one quick step up, close to the lower tile. So the feet are up before they reach the edge, and never slide through it.
            float fromLow = here < there ? MathF.Abs(off) : 1f - MathF.Abs(off), t = Math.Clamp(fromLow / 0.3f, 0f, 1f); t = t * t * (3f - 2f * t);
            float over = Column(n, next, y, upper), low = MathF.Min(here, there), high = MathF.Max(here, there), a = here < there ? north : over, b = here < there ? over : north; return (low + (high - low) * t, a + (b - a) * t);
        }
    }
}
