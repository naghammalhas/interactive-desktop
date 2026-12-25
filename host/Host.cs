// Interactive Desktop host. Compiled on the user's own computer from this source by install.ps1.
//   InteractiveDesktop.exe             run the desktop
//   InteractiveDesktop.exe --guard N   wait for process N, then put the desktop back (covers crashes)
//   InteractiveDesktop.exe --restore   put the desktop back now
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

[assembly: System.Reflection.AssemblyTitle("Interactive Desktop")]
[assembly: System.Reflection.AssemblyProduct("Interactive Desktop")]
[assembly: System.Reflection.AssemblyVersion("1.0.0.0")]

namespace InteractiveDesktop
{
    internal static class Program
    {
        public static readonly string Root = AppDomain.CurrentDomain.BaseDirectory, Data = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "data");

        [STAThread]
        static int Main(string[] a)
        {
            Native.SetProcessDpiAwarenessContext(new IntPtr(-4));
            if (a.Length > 0 && a[0] == "--restore") { Restore(); return 0; }
            if (a.Length > 1 && a[0] == "--guard")
            {
                try { Process.GetProcessById(int.Parse(a[1])).WaitForExit(); } catch { }
                Thread.Sleep(300); if (Process.GetProcessesByName("InteractiveDesktop").Length < 2) Restore(); return 0;
            }
            bool first; var one = new Mutex(true, "Local\\InteractiveDesktop.One", out first); if (!first) return 2;
            Directory.CreateDirectory(Data);
            Application.EnableVisualStyles();
            Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
            Application.ThreadException += delegate(object s, ThreadExceptionEventArgs e) { Log("error " + e.Exception); };
            AppDomain.CurrentDomain.UnhandledException += delegate(object s, UnhandledExceptionEventArgs e) { Log("fatal " + e.ExceptionObject); Native.ShowIcons(true); };
            try { Process.Start(new ProcessStartInfo(Application.ExecutablePath, "--guard " + Process.GetCurrentProcess().Id) { UseShellExecute = false, CreateNoWindow = true }); } catch { }
            var w = new World(); Application.Run(w); Restore(); GC.KeepAlive(one);
            if (w.Again) { one.ReleaseMutex(); one.Dispose(); Process.Start(Application.ExecutablePath); }
            return 0;
        }
        static void Restore() { Native.ShowIcons(true); Native.RepaintDesktop(); }
        public static void Log(string s)
        {
            try { string f = Path.Combine(Data, "host.log"); if (File.Exists(f) && new FileInfo(f).Length > 300000) File.Delete(f); File.AppendAllText(f, DateTime.Now.ToString("HH:mm:ss ") + s + "\r\n"); } catch { }
        }
    }

    internal sealed class World : Form
    {
        const string Origin = "https://interactive-desktop.example/";
        readonly WebView2 web = new WebView2(); readonly NotifyIcon tray = new NotifyIcon();
        readonly System.Windows.Forms.Timer look = new System.Windows.Forms.Timer(), mouse = new System.Windows.Forms.Timer(), later = new System.Windows.Forms.Timer();
        readonly JavaScriptSerializer js = new JavaScriptSerializer(); Dictionary<string, object> set = new Dictionary<string, object>();
        List<DesktopItem> items = new List<DesktopItem>(); readonly List<FileSystemWatcher> watch = new List<FileSystemWatcher>();
        AudioLevels audio; EventWaitHandle cmd; TypeBox type; readonly uint taskbarCreated = Native.RegisterWindowMessage("TaskbarCreated");
        bool ready, paused, locked, wasOver, moved, slow; int hiddenFor; IntPtr sink; Point lastPos; string shot; public bool Again; Sink sinkForm;

        public World()
        {
            js.MaxJsonLength = 8000000; LoadSettings();
            FormBorderStyle = FormBorderStyle.None; ShowInTaskbar = false; StartPosition = FormStartPosition.Manual; AutoScaleMode = AutoScaleMode.None;
            BackColor = Color.FromArgb(24, 20, 34); Text = "Interactive Desktop"; Rectangle b = Screen.PrimaryScreen.Bounds; Bounds = new Rectangle(-32000, -32000, b.Width, b.Height);
            web.Dock = DockStyle.Fill; web.DefaultBackgroundColor = BackColor; Controls.Add(web);
        }
        protected override bool ShowWithoutActivation { get { return true; } }
        protected override CreateParams CreateParams { get { CreateParams c = base.CreateParams; c.ExStyle |= 0x80 | 0x08000000; return c; } }

        bool Ar { get { return Get("lang", "ar") == "ar"; } }
        string Get(string k, string d) { object v; return set.TryGetValue(k, out v) && v != null ? Convert.ToString(v, System.Globalization.CultureInfo.InvariantCulture) : d; }
        bool On(string k, bool d) { return Get(k, d ? "True" : "False").ToLowerInvariant() == "true"; }
        string SetFile { get { return Path.Combine(Program.Data, "settings.json"); } }
        void LoadSettings() { try { set = js.Deserialize<Dictionary<string, object>>(File.ReadAllText(SetFile, Encoding.UTF8)) ?? set; } catch { } }
        static void Write(string f, string s) { string t = f + ".new"; File.WriteAllText(t, s, new UTF8Encoding(false)); if (File.Exists(f)) File.Replace(t, f, null); else File.Move(t, f); }
        void SaveSettings() { try { Write(SetFile, js.Serialize(set)); } catch (Exception e) { Program.Log("save " + e.Message); } }

        protected override async void OnLoad(EventArgs e)
        {
            base.OnLoad(e);
            Rectangle b = Screen.PrimaryScreen.Bounds; Rectangle all = SystemInformation.VirtualScreen; string how = DesktopLayer.Attach(Handle, b.X - all.X, b.Y - all.Y, b.Width, b.Height); Program.Log("start layer=" + how + " size=" + b.Width + "x" + b.Height);
            Tray(); Listen(); Links.Sync(On("startWithWindows", false));
            try
            {
                var o = new CoreWebView2EnvironmentOptions("--disable-background-networking --disable-component-update --disable-domain-reliability --no-pings --host-resolver-rules=\"MAP * ~NOTFOUND\" --disable-features=CalculateNativeWinOcclusion,msSmartScreenProtection,Translate,msEdgeUpdateLaunchServicesPreferredVersion --autoplay-policy=no-user-gesture-required", null, null, false);
                var env = await CoreWebView2Environment.CreateAsync(null, Path.Combine(Program.Data, "webview"), o);
                await web.EnsureCoreWebView2Async(env);
            }
            catch (Exception ex) { Program.Log("webview " + ex.Message); MessageBox.Show(Ar ? "مكوّن WebView2 من مايكروسوفت غير متوفر على هذا الجهاز." : "Microsoft's WebView2 runtime is missing on this computer.", "Interactive Desktop"); Close(); return; }
            CoreWebView2 c = web.CoreWebView2; CoreWebView2Settings s = c.Settings;
            s.AreDefaultContextMenusEnabled = false; s.AreDevToolsEnabled = false; s.IsStatusBarEnabled = false; s.IsZoomControlEnabled = false; s.IsReputationCheckingRequired = false; s.IsPasswordAutosaveEnabled = false; s.IsGeneralAutofillEnabled = false; s.AreBrowserAcceleratorKeysEnabled = false;
            c.SetVirtualHostNameToFolderMapping("interactive-desktop.example", Path.Combine(Program.Root, "worlds"), CoreWebView2HostResourceAccessKind.DenyCors);
            songs.Serve(c, c.Environment);
            c.NavigationStarting += delegate(object x, CoreWebView2NavigationStartingEventArgs n) { if (!n.Uri.StartsWith(Origin)) n.Cancel = true; };
            c.NewWindowRequested += delegate(object x, CoreWebView2NewWindowRequestedEventArgs n) { n.Handled = true; };
            c.PermissionRequested += delegate(object x, CoreWebView2PermissionRequestedEventArgs n) { n.State = CoreWebView2PermissionState.Deny; };
            c.WebMessageReceived += OnMessage;
            c.ProcessFailed += delegate(object x, CoreWebView2ProcessFailedEventArgs n) { Program.Log("webview process " + n.ProcessFailedKind); Again = n.ProcessFailedKind == CoreWebView2ProcessFailedKind.BrowserProcessExited; if (Again) Close(); else if (n.ProcessFailedKind == CoreWebView2ProcessFailedKind.RenderProcessExited) c.Reload(); };
            c.Navigate(Origin + "index.html");
            look.Interval = 600; look.Tick += delegate { Look(); }; look.Start();
            mouse.Interval = 16; mouse.Tick += delegate { mouse.Stop(); if (moved) { moved = false; Pointer("m", 0); } };
            later.Interval = 900; later.Tick += delegate { later.Stop(); SendItems(); };
            foreach (Environment.SpecialFolder f in new Environment.SpecialFolder[] { Environment.SpecialFolder.DesktopDirectory, Environment.SpecialFolder.CommonDesktopDirectory })
                try { var w = new FileSystemWatcher(Environment.GetFolderPath(f)); w.NotifyFilter = NotifyFilters.FileName | NotifyFilters.DirectoryName; w.SynchronizingObject = this; FileSystemEventHandler h = delegate { later.Stop(); later.Start(); }; w.Created += h; w.Deleted += h; w.Renamed += delegate { later.Stop(); later.Start(); }; w.EnableRaisingEvents = true; watch.Add(w); } catch { }
            Microsoft.Win32.SystemEvents.SessionSwitch += OnSession; Microsoft.Win32.SystemEvents.DisplaySettingsChanged += OnDisplay;
            sinkForm = new Sink(this); sink = sinkForm.Handle;
            var rd = new Native.RAWINPUTDEVICE[1]; rd[0].Page = 1; rd[0].Usage = 2; rd[0].Flags = 0x100; rd[0].Target = sink;
            Native.RegisterRawInputDevices(rd, 1, (uint)Marshal.SizeOf(typeof(Native.RAWINPUTDEVICE)));
            audio = new AudioLevels(delegate(float l, float m, float h) { try { BeginInvoke(new Action(delegate { if (ready && !paused) Send("audio", "l", l, "m", m, "h", h); })); } catch { } });
            if (On("sound", true)) audio.Start();
        }
        void OnSession(object s, Microsoft.Win32.SessionSwitchEventArgs e) { locked = e.Reason == Microsoft.Win32.SessionSwitchReason.SessionLock; }
        void OnDisplay(object s, EventArgs e) { Rectangle b = Screen.PrimaryScreen.Bounds, all = SystemInformation.VirtualScreen; Native.SetWindowPos(Handle, IntPtr.Zero, b.X - all.X, b.Y - all.Y, b.Width, b.Height, 0x0014); }

        // ---- page <-> host ------------------------------------------------------------
        void Send(string t, params object[] kv)
        {
            if (web.CoreWebView2 == null) return; var d = new Dictionary<string, object>(); d["t"] = t; for (int i = 0; i + 1 < kv.Length; i += 2) d[(string)kv[i]] = kv[i + 1];
            try { web.CoreWebView2.PostWebMessageAsJson(js.Serialize(d)); } catch (Exception e) { Program.Log("send " + e.Message); }
        }
        // the diary matters: the first save of each day first puts yesterday's file aside, the last 30 copies stay
        string Copies { get { return Path.Combine(Program.Data, "copies"); } }
        void KeepCopy()
        {
            try
            {
                string f = Path.Combine(Copies, "mine-" + DateTime.Now.ToString("yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture) + ".json"); if (!File.Exists(UserFile) || File.Exists(f)) return;
                js.DeserializeObject(File.ReadAllText(UserFile, Encoding.UTF8)); Directory.CreateDirectory(Copies); File.Copy(UserFile, f);
                string[] old = Directory.GetFiles(Copies, "mine-*.json"); Array.Sort(old, StringComparer.Ordinal); for (int i = 0; i < old.Length - 30; i++) File.Delete(old[i]);
            }
            catch (Exception e) { Program.Log("copy " + e.Message); }
        }
        object ReadMine()
        {
            if (!File.Exists(UserFile)) return null;
            try { object o = js.DeserializeObject(File.ReadAllText(UserFile, Encoding.UTF8)); if (o != null) return o; } catch (Exception e) { Program.Log("mine unreadable: " + e.Message); }
            try { File.Copy(UserFile, UserFile + ".unreadable", true); } catch { }
            try { if (Directory.Exists(Copies)) { string[] all = Directory.GetFiles(Copies, "mine-*.json"); Array.Sort(all, StringComparer.Ordinal); for (int i = all.Length - 1; i >= 0; i--) try { object o = js.DeserializeObject(File.ReadAllText(all[i], Encoding.UTF8)); if (o != null) { Program.Log("notes restored from " + Path.GetFileName(all[i])); return o; } } catch { } } } catch { }
            return null;
        }
        string UserFile { get { return Path.Combine(Program.Data, "mine.json"); } }
        void SendItems()
        {
            try { items = Items.Read(Ar); } catch (Exception e) { Program.Log("items " + e.Message); }
            var l = new List<object>(); foreach (DesktopItem i in items) { var d = new Dictionary<string, object>(); d["id"] = i.Id; d["name"] = i.Name; d["kind"] = i.Kind; d["ext"] = i.Ext; d["app"] = i.App; l.Add(d); }
            Send("items", "items", l);
        }
        static string S(Dictionary<string, object> m, string k) { object v; return m.TryGetValue(k, out v) && v != null ? Convert.ToString(v, System.Globalization.CultureInfo.InvariantCulture) : ""; }
        static double N(Dictionary<string, object> m, string k) { double d; return double.TryParse(S(m, k), System.Globalization.NumberStyles.Any, System.Globalization.CultureInfo.InvariantCulture, out d) ? d : 0; }

        void OnMessage(object o, CoreWebView2WebMessageReceivedEventArgs e)
        {
            if (!e.Source.StartsWith(Origin)) return;
            Dictionary<string, object> m; try { m = js.Deserialize<Dictionary<string, object>>(e.WebMessageAsJson); } catch { return; }
            switch (S(m, "t"))
            {
                case "ready":
                    ready = true; object mine = ReadMine();
                    Send("init", "settings", set, "mine", mine); SendItems();
                    Native.ShowIcons(On("windowsIcons", false)); Send("icons", "on", On("windowsIcons", false)); Program.Log("page ready"); break;
                case "open":
                    string id = S(m, "id"); DesktopItem it = items.Find(delegate(DesktopItem x) { return x.Id == id; });
                    if (it != null) try { Items.Open(it); } catch (Exception ex) { Program.Log("open " + ex.Message); } break;
                case "icons": Icons(S(m, "on").ToLowerInvariant() == "true"); break;
                case "set": Put(S(m, "key"), m.ContainsKey("value") ? m["value"] : null); break;
                case "save": try { KeepCopy(); Write(UserFile, js.Serialize(m["mine"])); } catch (Exception ex) { Program.Log("mine " + ex.Message); } break;
                case "type": Type(m); break;
                case "radio": Radio(S(m, "do")); break;
                case "stop": Close(); break;
                case "log": Program.Log("page " + S(m, "s")); break;
            }
        }
        void Put(string k, object v)
        {
            if (Array.IndexOf(new string[] { "world", "look", "lang", "sound", "time", "tools", "windowsIcons", "talk", "clock24", "daily", "dailyOn", "waves", "wavesVol", "radioVol" }, k) < 0) return;
            set[k] = v; SaveSettings();
            if (k == "sound") { if (On("sound", true)) audio.Start(); else audio.Stop(); }
            if (k == "lang") { SendItems(); Tray(); }
        }
        // ---- the radio: names of the songs in the Music folder, and two places it can open. Songs are only played, never copied or sent.
        static string Music { get { return Environment.GetFolderPath(Environment.SpecialFolder.MyMusic); } } readonly Songs songs = new Songs(Music);
        void Radio(string what)
        {
            try
            {
                if (what == "folder") { Process.Start(new ProcessStartInfo(Music) { UseShellExecute = true }); return; }
                if (what == "web") { Process.Start(new ProcessStartInfo("https://www.youtube.com/results?search_query=" + Uri.EscapeDataString(Ar ? "\u0641\u064a\u0631\u0648\u0632" : "Fairuz songs")) { UseShellExecute = true }); return; }
                if (what != "list") return;
                ThreadPool.QueueUserWorkItem(delegate { List<object> l; try { l = songs.Read(); } catch { l = new List<object>(); } try { BeginInvoke(new Action(delegate { Send("songs", "items", l); })); } catch { } });
            }
            catch (Exception e) { Program.Log("radio " + e.Message); }
        }
        void Icons(bool on) { Native.ShowIcons(on); Put("windowsIcons", on); Send("icons", "on", on); Tray(); }

        void Type(Dictionary<string, object> m)
        {
            if (type != null) { try { type.Close(); } catch { } type = null; }
            double k = web.Width / Math.Max(1, N(m, "vw")); string id = S(m, "id");
            var r = new Rectangle((int)(N(m, "x") * k), (int)(N(m, "y") * k), (int)(N(m, "w") * k), (int)(N(m, "h") * k)); r.Offset(Screen.PrimaryScreen.Bounds.Location);
            type = new TypeBox(r, S(m, "value").Replace("\r", "").Replace("\n", "\r\n"), S(m, "multi") == "True", Ar, Hex(S(m, "back"), Color.Ivory), Hex(S(m, "fore"), Color.Black), "Segoe UI", (float)(Math.Max(10, N(m, "size")) * k));
            type.Finished += delegate(string t, bool ok) { Send("typed", "id", id, "text", t.Replace("\r\n", "\n"), "ok", ok); };
            type.FormClosed += delegate { type = null; };
            type.Show();
        }
        static Color Hex(string s, Color d) { try { return ColorTranslator.FromHtml(s); } catch { return d; } }

        // ---- mouse: only while the desktop itself is under the pointer --------------------
        internal void RawMouse(ushort flags, short wheel)
        {
            if (!ready || paused) return; Native.POINT p; Native.GetCursorPos(out p); bool over = Over(p);
            if (over) lastPos = new Point(p.X, p.Y);
            if (!over) { if (wasOver) { wasOver = false; Send("mouse", "k", "l"); } if ((flags & 2) != 0) Pointer("u", 0); return; }
            wasOver = true;
            if (flags == 0) { moved = true; if (!mouse.Enabled) mouse.Start(); return; }
            if ((flags & 1) != 0) Pointer("d", 0);
            if ((flags & 2) != 0) Pointer("u", 0);
            if ((flags & 0x400) != 0) Pointer("w", wheel);
        }
        void Pointer(string k, int w)
        {
            Rectangle b = Screen.PrimaryScreen.Bounds; Send("mouse", "k", k, "x", Math.Round((lastPos.X - b.X) / (double)b.Width, 5), "y", Math.Round((lastPos.Y - b.Y) / (double)b.Height, 5), "w", w);
        }
        bool Over(Native.POINT p)
        {
            IntPtr h = Native.WindowFromPoint(p); string c = Native.Class(h);
            if (c == "SysListView32") { IntPtr dv; return h == Native.IconList(out dv); }
            if (c == "SHELLDLL_DefView") { IntPtr dv; Native.IconList(out dv); return h == dv; }
            if (c == "WorkerW" || c == "Progman") return true;
            uint pid; Native.GetWindowThreadProcessId(h, out pid); return h == Handle || h == web.Handle || (pid == Process.GetCurrentProcess().Id && (type == null || h != type.Handle) && c.StartsWith("Chrome"));
        }

        // ---- staying light: sleep when nothing of the desktop can be seen --------------------
        void Look()
        {
            if (!Native.IsWindow(Handle)) return;
            bool cover = locked || Covered(); if (shot != null) cover = false;
            if (cover != paused) { paused = cover; hiddenFor = 0; if (audio != null) audio.Paused = paused; if (!paused && !web.Visible) web.Visible = true; Send("pause", "on", paused); }
            if (paused && web.Visible && ++hiddenFor > 25) { web.Visible = false; try { web.CoreWebView2.MemoryUsageTargetLevel = CoreWebView2MemoryUsageTargetLevel.Low; } catch { } }
            if (!paused && hiddenFor != 0) { hiddenFor = 0; try { web.CoreWebView2.MemoryUsageTargetLevel = CoreWebView2MemoryUsageTargetLevel.Normal; } catch { } }
            bool bat = SystemInformation.PowerStatus.PowerLineStatus == PowerLineStatus.Offline; if (bat != slow) { slow = bat; Send("battery", "on", bat); }
            if (ready && !On("windowsIcons", false) && Native.IconsVisible()) Native.ShowIcons(false); // Explorer refreshed itself
        }
        bool Covered()
        {
            Rectangle wa = Screen.PrimaryScreen.WorkingArea; bool full = false; uint me = (uint)Process.GetCurrentProcess().Id;
            using (Region left = new Region(wa))
            {
                Native.EnumWindows(delegate(IntPtr h, IntPtr l)
                {
                    if (!Native.IsWindowVisible(h) || Native.IsIconic(h)) return true; int v;
                    if (Native.DwmGetWindowAttribute(h, 14, out v, 4) == 0 && v != 0) return true; // on another virtual desktop, or suspended
                    int ex = Native.GetWindowLong(h, -20); if ((ex & 0x80000) != 0 && (ex & 0x20) != 0) return true; // see-through overlay
                    string c = Native.Class(h); if (c == "Progman" || c == "WorkerW" || c == "Shell_TrayWnd") return true;
                    uint pid; Native.GetWindowThreadProcessId(h, out pid); if (pid == me) return true;
                    Native.RECT r; if (Native.DwmGetWindowAttribute(h, 9, out r, 16) != 0) Native.GetWindowRect(h, out r);
                    var q = Rectangle.FromLTRB(r.Left, r.Top, r.Right, r.Bottom); if (q.Width < 60 || q.Height < 60) return true;
                    if (q.Contains(wa)) { full = true; return false; }
                    left.Exclude(q); return true;
                }, IntPtr.Zero);
                if (full) return true; double area = 0; using (var mx = new System.Drawing.Drawing2D.Matrix()) foreach (RectangleF f in left.GetRegionScans(mx)) area += f.Width * f.Height;
                return area < wa.Width * (double)wa.Height * 0.02;
            }
        }

        // ---- commands from interactive-desktop.ps1 ------------------------------------------
        void Listen()
        {
            cmd = new EventWaitHandle(false, EventResetMode.AutoReset, "Local\\InteractiveDesktop.Command");
            var th = new Thread(delegate() { while (true) { cmd.WaitOne(); try { BeginInvoke(new Action(Command)); } catch { return; } } }); th.IsBackground = true; th.Start();
        }
        async void Command()
        {
            string f = Path.Combine(Program.Data, "command.txt"), s; try { s = File.ReadAllText(f, Encoding.UTF8).Trim(); File.Delete(f); } catch { return; }
            Program.Log("command " + s); string[] p = s.Split(new char[] { ' ' }, 2); string a = p.Length > 1 ? p[1] : "";
            if (p[0] == "stop") Close();
            else if (p[0] == "uninstall") { Links.Remove(); Close(); }
            else if (p[0] == "icons") Icons(a == "show");
            else if (p[0] == "reload") { LoadSettings(); Links.Sync(On("startWithWindows", false)); if (On("sound", true)) audio.Start(); else audio.Stop(); Tray(); web.CoreWebView2.Reload(); }
            else if (p[0] == "shot")
            {
                shot = a; Look(); await System.Threading.Tasks.Task.Delay(6000);
                try { using (var o = File.Create(a)) await web.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png, o); } catch (Exception e) { Program.Log("shot " + e.Message); }
                shot = null;
            }
        }

        // ---- tray menu: always reachable, whatever the world is doing ------------------------
        void Tray()
        {
            var m = new ContextMenuStrip(); m.RightToLeft = Ar ? RightToLeft.Yes : RightToLeft.No;
            bool shown = On("windowsIcons", false);
            m.Items.Add(Ar ? "تغيير العالم…" : "Change world…", null, delegate { ShowDesktop(); Send("chooser"); });
            m.Items.Add(shown ? (Ar ? "إخفاء أيقونات ويندوز" : "Hide Windows icons") : (Ar ? "إظهار أيقونات ويندوز" : "Show Windows icons"), null, delegate { Icons(!On("windowsIcons", false)); });
            m.Items.Add(new ToolStripSeparator()); m.Items.Add(Ar ? "إيقاف سطح المكتب التفاعلي" : "Stop Interactive Desktop", null, delegate { Close(); });
            tray.ContextMenuStrip = m; tray.Text = Ar ? "سطح المكتب التفاعلي" : "Interactive Desktop";
            if (tray.Icon == null)
            {
                using (var bmp = new Bitmap(32, 32)) { using (Graphics g = Graphics.FromImage(bmp)) { g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias; using (var b = new SolidBrush(Color.FromArgb(255, 176, 66))) g.FillEllipse(b, 2, 2, 28, 28); g.FillPolygon(Brushes.White, new Point[] { new Point(16, 5), new Point(24, 14), new Point(16, 25), new Point(8, 14) }); g.DrawLine(new Pen(Color.FromArgb(200, 80, 50), 1.6f), 16, 5, 16, 25); g.DrawLine(new Pen(Color.FromArgb(200, 80, 50), 1.6f), 8, 14, 24, 14); } tray.Icon = Icon.FromHandle(bmp.GetHicon()); }
                tray.Visible = true;
            }
        }
        static void ShowDesktop() { try { Type t = System.Type.GetTypeFromProgID("Shell.Application"); object o = Activator.CreateInstance(t); t.InvokeMember("MinimizeAll", System.Reflection.BindingFlags.InvokeMethod, null, o, null); } catch { } }

        internal void ShellRestarted() { Program.Log("explorer restarted"); Again = true; Close(); }
        internal uint TaskbarCreated { get { return taskbarCreated; } }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            Native.ShowIcons(true); tray.Visible = false; look.Stop(); if (audio != null) audio.Stop();
            Microsoft.Win32.SystemEvents.SessionSwitch -= OnSession; Microsoft.Win32.SystemEvents.DisplaySettingsChanged -= OnDisplay;
            Program.Log("stop"); base.OnFormClosing(e);
        }

        /// <summary>Hidden top-level window: receives raw mouse input and shell messages.</summary>
        sealed class Sink : Form
        {
            readonly World w; readonly byte[] buf = new byte[256];
            public Sink(World w) { this.w = w; ShowInTaskbar = false; }
            protected override void WndProc(ref Message m)
            {
                if (m.Msg == 0xFF)
                {
                    uint n = 256, hd = (uint)(8 + 2 * IntPtr.Size); uint got = Native.GetRawInputData(m.LParam, 0x10000003, buf, ref n, hd);
                    if (got != 0xFFFFFFFF && got >= hd + 12 && BitConverter.ToUInt32(buf, 0) == 0) w.RawMouse(BitConverter.ToUInt16(buf, (int)hd + 4), BitConverter.ToInt16(buf, (int)hd + 6));
                }
                else if (m.Msg == w.TaskbarCreated) w.ShellRestarted();
                base.WndProc(ref m);
            }
        }
    }
}
