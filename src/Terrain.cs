using System;
using System.IO;
using System.Runtime.InteropServices;
using UnityEngine;
using UObject = UnityEngine.Object;

namespace FF6TwoDHD
{
    /// <summary>A map rebuilt as a 3D landscape by tools/build_terrain.py. Height points toward the camera (-Z).</summary>
    public class Terrain
    {
        public readonly string Name;
        public readonly int RegionW, RegionH;
        public readonly GameObject Go;
        readonly Mesh mesh; readonly Texture2D tex; readonly Material mat;
        readonly byte[] snow; readonly int pad, step, snowW, snowH;

        /// <summary>What maps.txt says about a map id, cut at every |. It holds lines like 19=Map_20030. What follows after the first | is about the light, see Story, or about the camera, see View, for a painted scene see Stage, for the march at the beginning see March, and "| only !1:13" keeps the 3D place for one part of the story: at any other time the map stays as the game draws it.</summary>
        public static string[] LineFor(string folder, int mapId)
        {
            var list = Path.Combine(folder, "maps.txt"); if (!File.Exists(list)) return null;
            foreach (var line in File.ReadAllLines(list)) { var parts = line.Split('|'); int eq = parts[0].IndexOf('='); if (eq > 0 && parts[0].Substring(0, eq).Trim() == mapId.ToString()) return parts; }
            return null;
        }

        /// <summary>"| from 73 4" in maps.txt: the first tile (column, row) of the sheet that the game uses for this map, if it is another one than for the map the 3D place was built for.</summary>
        public static Vector2? From(string folder, int mapId)
        {
            var parts = LineFor(folder, mapId); if (parts != null) foreach (var rule in parts) { var w = rule.Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries); if (w.Length == 3 && w[0] == "from") return new Vector2(int.Parse(w[1]), int.Parse(w[2])) * 16f; }
            return null;
        }

        /// <summary>Find the landscape for a map id.</summary>
        public static string FileFor(string folder, int mapId)
        {
            var parts = LineFor(folder, mapId); if (parts == null || !Story.Now(parts)) return null; var name = parts[0].Substring(parts[0].IndexOf('=') + 1).Trim();
            foreach (var end in new[] { ".world", ".terrain" }) { var f = Path.Combine(folder, name + end); if (File.Exists(f)) return f; }
            return null;
        }

        static T[] Read<T>(BinaryReader r, int count) where T : struct
        {
            int size = Marshal.SizeOf<T>() * count; var b = r.ReadBytes(size);
            if (b.Length != size) throw new InvalidDataException("the landscape file is cut short");
            return MemoryMarshal.Cast<byte, T>(b).ToArray();
        }

        public Terrain(string file, Material gameMapMaterial, int layer)
        {
            Name = Path.GetFileNameWithoutExtension(file);
            using var r = new BinaryReader(File.OpenRead(file));
            if (new string(r.ReadChars(4)) != "F6T2") throw new InvalidDataException("not a landscape file this version can read; run tools/build_terrain.py again");
            var h = Read<int>(r, 10); int tw = h[0], th = h[1], points = h[2], corners = h[3];
            RegionW = h[4]; RegionH = h[5]; pad = h[6]; step = h[7]; snowW = h[8]; snowH = h[9];
            var v = Read<Vector3>(r, points); var uv = Read<Vector2>(r, points); var t = Read<int>(r, corners); snow = r.ReadBytes(snowW * snowH);
            var px = r.ReadBytes(tw * th * 4); if (px.Length != tw * th * 4) throw new InvalidDataException("the landscape file is cut short");

            tex = new Texture2D(tw, th, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave };
            tex.LoadRawTextureData(px); tex.Apply(false, true);
            mesh = new Mesh { name = Name, indexFormat = UnityEngine.Rendering.IndexFormat.UInt32, hideFlags = HideFlags.HideAndDontSave };
            mesh.vertices = v; mesh.uv = uv; mesh.triangles = t; mesh.RecalculateBounds();
            mat = new Material(gameMapMaterial) { mainTexture = tex, hideFlags = HideFlags.HideAndDontSave };
            Go = new GameObject("FF6TwoDHD_" + Name) { layer = layer, hideFlags = HideFlags.HideAndDontSave };
            Go.AddComponent<MeshFilter>().sharedMesh = mesh; Go.AddComponent<MeshRenderer>().sharedMaterial = mat;
            Go.SetActive(false);
        }

        /// <summary>Is there open snow at this map position?</summary>
        public bool Snow(float x, float y)
        {
            int cx = Mathf.FloorToInt((x + RegionW * 0.5f + pad) / step), cy = Mathf.FloorToInt((RegionH * 0.5f - y + pad) / step);
            return cx >= 0 && cy >= 0 && cx < snowW && cy < snowH && snow[cy * snowW + cx] != 0;
        }

        public void Dispose() { UObject.Destroy(Go); UObject.Destroy(mesh); UObject.Destroy(tex); UObject.Destroy(mat); }
    }
}
