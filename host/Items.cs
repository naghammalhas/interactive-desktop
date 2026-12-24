// Reads the names of what is on the person's desktop so the world can draw a small icon for each.
// Read-only: nothing on the desktop is ever moved, renamed, changed or deleted.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Reflection;

namespace InteractiveDesktop
{
    internal sealed class DesktopItem { public string Id, Name, Ext, App, Kind, Path; }

    internal static class Items
    {
        public static List<DesktopItem> Read(bool arabic)
        {
            var list = new List<DesktopItem>();
            string a = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), b = Environment.GetFolderPath(Environment.SpecialFolder.CommonDesktopDirectory);
            foreach (string dir in new string[] { a, b })
            {
                if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) continue;
                foreach (string p in Directory.GetFileSystemEntries(dir))
                {
                    try
                    {
                        FileAttributes at = File.GetAttributes(p);
                        if ((at & (FileAttributes.Hidden | FileAttributes.System)) != 0) continue;
                        var it = new DesktopItem(); it.Path = p; it.App = "";
                        bool folder = (at & FileAttributes.Directory) != 0;
                        it.Ext = folder ? "" : System.IO.Path.GetExtension(p).ToLowerInvariant();
                        it.Name = folder ? System.IO.Path.GetFileName(p) : System.IO.Path.GetFileNameWithoutExtension(p);
                        it.Kind = folder ? "folder" : "file";
                        if (it.Ext == ".lnk" || it.Ext == ".url" || it.Ext == ".appref-ms")
                        {
                            it.Kind = "link"; string t = it.Ext == ".lnk" ? Target(p) : "";
                            if (it.Ext == ".url") it.App = "url";
                            if (t.Length > 0)
                            {
                                if (Directory.Exists(t)) it.Kind = "folder";
                                else { string te = System.IO.Path.GetExtension(t).ToLowerInvariant(); if (te == ".exe") it.App = System.IO.Path.GetFileNameWithoutExtension(t).ToLowerInvariant(); else { it.Kind = "file"; it.Ext = te; } }
                            }
                        }
                        list.Add(it);
                    }
                    catch { }
                }
            }
            list.Sort(delegate(DesktopItem x, DesktopItem y)
            {
                int k = Rank(x) - Rank(y); return k != 0 ? k : string.Compare(x.Name, y.Name, StringComparison.CurrentCultureIgnoreCase);
            });
            var pc = new DesktopItem(); pc.Name = arabic ? "هذا الكمبيوتر" : "This PC"; pc.Kind = "pc"; pc.Path = "shell:MyComputerFolder";
            var rb = new DesktopItem(); rb.Name = arabic ? "سلة المحذوفات" : "Recycle Bin"; rb.Kind = "bin"; rb.Path = "shell:RecycleBinFolder";
            pc.Ext = rb.Ext = pc.App = rb.App = ""; list.Insert(0, pc); list.Insert(1, rb);
            for (int i = 0; i < list.Count; i++) list[i].Id = "i" + i;
            return list;
        }
        static int Rank(DesktopItem i) { return i.Kind == "link" ? 0 : i.Kind == "folder" ? 1 : 2; }

        static string Target(string lnk)
        {
            object sh = null;
            try
            {
                Type t = Type.GetTypeFromProgID("WScript.Shell"); sh = Activator.CreateInstance(t);
                object s = t.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, sh, new object[] { lnk });
                return (string)s.GetType().InvokeMember("TargetPath", BindingFlags.GetProperty, null, s, null) ?? "";
            }
            catch { return ""; }
        }

        /// <summary>Same as a double click on the real item. The path comes from our own list, never from the page.</summary>
        public static void Open(DesktopItem i)
        {
            var p = i.Path.StartsWith("shell:") ? new ProcessStartInfo("explorer.exe", i.Path) : new ProcessStartInfo(i.Path);
            p.UseShellExecute = true;
            if (File.Exists(i.Path)) p.WorkingDirectory = System.IO.Path.GetDirectoryName(i.Path);
            Process.Start(p);
        }
    }
}
