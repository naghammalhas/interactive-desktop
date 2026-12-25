// Puts a window between the wallpaper and the desktop icons.
using System;

namespace InteractiveDesktop
{
    internal static class DesktopLayer
    {
        /// <summary>x and y count from the top left corner of all screens together. Attach and return a short description of the layout that was found.</summary>
        public static string Attach(IntPtr win, int x, int y, int w, int h)
        {
            IntPtr progman = Native.FindWindow("Progman", null), res;
            if (progman == IntPtr.Zero) return "no-desktop";
            // Undocumented but long-standing: asks the shell to create the layer behind the icons.
            Native.SendMessageTimeout(progman, 0x052C, new IntPtr(0xD), IntPtr.Zero, 0, 1000, out res);
            Native.SendMessageTimeout(progman, 0x052C, new IntPtr(0xD), new IntPtr(1), 0, 1000, out res);

            // Our window becomes a plain child window: no frame, no taskbar button, never activated.
            int st = Native.GetWindowLong(win, -16);
            Native.SetWindowLong(win, -16, (st & ~unchecked((int)0x80000000)) | 0x40000000);

            IntPtr worker = IntPtr.Zero;
            Native.EnumWindows(delegate(IntPtr t, IntPtr l)
            {
                if (Native.FindWindowEx(t, IntPtr.Zero, "SHELLDLL_DefView", null) != IntPtr.Zero)
                    worker = Native.FindWindowEx(IntPtr.Zero, t, "WorkerW", null);
                return true;
            }, IntPtr.Zero);

            // Windows 11 24H2 and later: Progman itself holds the icons, and the wallpaper layer is its child.
            IntPtr dv = Native.FindWindowEx(progman, IntPtr.Zero, "SHELLDLL_DefView", null);
            IntPtr childWorker = Native.FindWindowEx(progman, IntPtr.Zero, "WorkerW", null);
            bool raised = (Native.GetWindowLong(progman, -20) & 0x00200000) != 0; // WS_EX_NOREDIRECTIONBITMAP
            if (raised && dv != IntPtr.Zero)
            {
                int ex = Native.GetWindowLong(win, -20);
                Native.SetWindowLong(win, -20, ex | 0x80000); // WS_EX_LAYERED, needed under a raised desktop
                Native.SetLayeredWindowAttributes(win, 0, 255, 2);
                Native.SetParent(win, progman);
                Native.SetWindowPos(win, dv, x, y, w, h, 0x0010 | 0x0040);           // directly below the icons
                if (childWorker != IntPtr.Zero) Native.SetWindowPos(childWorker, win, 0, 0, 0, 0, 0x0013); // wallpaper below us
                return "raised-24H2";
            }
            IntPtr parent = worker != IntPtr.Zero ? worker : progman;
            Native.SetParent(win, parent);
            Native.SetWindowPos(win, IntPtr.Zero, x, y, w, h, 0x0010 | 0x0040);
            return worker != IntPtr.Zero ? "workerw" : "progman";
        }
    }
}
