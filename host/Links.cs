// The only two things kept outside our own folder: a Start menu shortcut, and (only when the person asked for it)
// the per-user entry that starts the desktop together with Windows. Uninstall removes both.
using System;
using System.IO;
using System.Reflection;
using System.Windows.Forms;
using Microsoft.Win32;

namespace InteractiveDesktop
{
    internal static class Links
    {
        const string RunKey = "Software\\Microsoft\\Windows\\CurrentVersion\\Run", Name = "InteractiveDesktop";
        static string Shortcut { get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "Interactive Desktop.lnk"); } }

        public static void Sync(bool startWithWindows)
        {
            try
            {
                using (RegistryKey k = Registry.CurrentUser.CreateSubKey(RunKey))
                    if (startWithWindows) k.SetValue(Name, "\"" + Application.ExecutablePath + "\""); else if (k.GetValue(Name) != null) k.DeleteValue(Name, false);
            }
            catch (Exception e) { Program.Log("startup entry " + e.Message); }
            try
            {
                object sh = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
                object s = sh.GetType().InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, sh, new object[] { Shortcut });
                s.GetType().InvokeMember("TargetPath", BindingFlags.SetProperty, null, s, new object[] { Application.ExecutablePath });
                s.GetType().InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, s, new object[] { Program.Root });
                s.GetType().InvokeMember("Save", BindingFlags.InvokeMethod, null, s, null);
            }
            catch (Exception e) { Program.Log("shortcut " + e.Message); }
        }
        public static void Remove()
        {
            try { using (RegistryKey k = Registry.CurrentUser.OpenSubKey(RunKey, true)) if (k != null) k.DeleteValue(Name, false); } catch { }
            try { File.Delete(Shortcut); } catch { }
        }
    }
}
