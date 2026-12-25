// The radio's songs. They stay where they are, in the Music folder: the page gets a short id for each one, never its place on the disk,
// and reads it piece by piece from here. Nothing is copied or sent anywhere.
using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using Microsoft.Web.WebView2.Core;

namespace InteractiveDesktop
{
    internal sealed class Songs
    {
        public const string Origin = "https://radio.interactive-desktop.example/";
        static readonly string[] Ext = { ".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".flac" };
        static readonly string[] Mime = { "audio/mpeg", "audio/mp4", "audio/aac", "audio/ogg", "audio/ogg", "audio/wav", "audio/flac" };
        const int Piece = 1 << 20; readonly string dir; volatile Dictionary<string, string> map = new Dictionary<string, string>();
        public Songs(string dir) { this.dir = dir; }

        public List<object> Read()
        {
            var l = new List<object>(); var m = new Dictionary<string, string>(); using (var md = MD5.Create()) Walk(dir, 0, l, m, md); map = m; return l;
        }
        static void Walk(string d, int deep, List<object> l, Dictionary<string, string> m, MD5 md)
        {
            string[] f; try { f = Directory.GetFiles(d); } catch { return; } Array.Sort(f, StringComparer.CurrentCultureIgnoreCase);
            foreach (string p in f)
            {
                if (l.Count >= 500) return; string x = Path.GetExtension(p).ToLowerInvariant(); if (Array.IndexOf(Ext, x) < 0) continue;
                string id = BitConverter.ToString(md.ComputeHash(Encoding.UTF8.GetBytes(p)), 0, 8).Replace("-", "").ToLowerInvariant() + x; if (m.ContainsKey(id)) continue; m[id] = p;
                var o = new Dictionary<string, object>(); o["u"] = id; o["n"] = Path.GetFileNameWithoutExtension(p); l.Add(o);
            }
            if (deep >= 3) return; string[] s; try { s = Directory.GetDirectories(d); } catch { return; } Array.Sort(s, StringComparer.CurrentCultureIgnoreCase);
            foreach (string p in s) try { if ((File.GetAttributes(p) & (FileAttributes.ReparsePoint | FileAttributes.Hidden)) == 0) Walk(p, deep + 1, l, m, md); } catch { }
        }

        public void Serve(CoreWebView2 c, CoreWebView2Environment env)
        {
            c.AddWebResourceRequestedFilter(Origin + "*", CoreWebView2WebResourceContext.All);
            c.WebResourceRequested += delegate(object s, CoreWebView2WebResourceRequestedEventArgs e)
            {
                string uri = e.Request.Uri, p; if (!uri.StartsWith(Origin)) return; string id = uri.Substring(Origin.Length);
                try
                {
                    if (!map.TryGetValue(id, out p) || !File.Exists(p)) { e.Response = env.CreateWebResourceResponse(null, 404, "Not Found", ""); return; }
                    using (var f = new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
                    {
                        long len = f.Length, a = 0, b = len - 1; string r = e.Request.Headers.Contains("Range") ? e.Request.Headers.GetHeader("Range") : "";
                        if (r.StartsWith("bytes=")) { string[] q = r.Substring(6).Split(',')[0].Split('-'); long v; if (q[0] == "") { if (long.TryParse(q[1], out v)) a = Math.Max(0, len - v); } else { long.TryParse(q[0], out a); if (q.Length > 1 && long.TryParse(q[1], out v)) b = Math.Min(b, v); } }
                        if (a >= len) { e.Response = env.CreateWebResourceResponse(null, 416, "Range Not Satisfiable", "Content-Range: bytes */" + len); return; }
                        b = Math.Min(b, a + Piece - 1); var buf = new byte[b - a + 1]; f.Position = a; int n = 0, k; while (n < buf.Length && (k = f.Read(buf, n, buf.Length - n)) > 0) n += k;
                        e.Response = env.CreateWebResourceResponse(new MemoryStream(buf, 0, n), 206, "Partial Content", "Content-Type: " + Mime[Array.IndexOf(Ext, Path.GetExtension(p).ToLowerInvariant())] + "\r\nAccept-Ranges: bytes\r\nContent-Length: " + n + "\r\nContent-Range: bytes " + a + "-" + (a + n - 1) + "/" + len + "\r\nCache-Control: no-store");
                    }
                }
                catch { e.Response = env.CreateWebResourceResponse(null, 404, "Not Found", ""); }
            };
        }
    }
}
