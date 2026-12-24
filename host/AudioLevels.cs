// Reads how loud the sound that is already playing is (three numbers: low, mid, high).
// Samples are measured in memory and dropped at once. Nothing is recorded, saved or sent.
using System;
using System.Runtime.InteropServices;
using System.Threading;

namespace InteractiveDesktop
{
    [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] internal class MMDeviceEnumerator { }

    [ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IMMDeviceEnumerator
    {
        [PreserveSig] int EnumAudioEndpoints(int flow, int mask, out IntPtr devices);
        [PreserveSig] int GetDefaultAudioEndpoint(int flow, int role, out IMMDevice dev);
    }
    [ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IMMDevice
    {
        [PreserveSig] int Activate(ref Guid iid, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o);
        [PreserveSig] int OpenPropertyStore(int access, out IntPtr store);
        [PreserveSig] int GetId([MarshalAs(UnmanagedType.LPWStr)] out string id);
    }
    [ComImport, Guid("1CB9AD4C-DBFA-4C32-B178-C2F568A703B2"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IAudioClient
    {
        [PreserveSig] int Initialize(int mode, int flags, long dur, long period, IntPtr fmt, IntPtr session);
        [PreserveSig] int GetBufferSize(out uint n);
        [PreserveSig] int GetStreamLatency(out long l);
        [PreserveSig] int GetCurrentPadding(out uint n);
        [PreserveSig] int IsFormatSupported(int mode, IntPtr fmt, out IntPtr closest);
        [PreserveSig] int GetMixFormat(out IntPtr fmt);
        [PreserveSig] int GetDevicePeriod(out long a, out long b);
        [PreserveSig] int Start();
        [PreserveSig] int Stop();
        [PreserveSig] int Reset();
        [PreserveSig] int SetEventHandle(IntPtr h);
        [PreserveSig] int GetService(ref Guid iid, [MarshalAs(UnmanagedType.IUnknown)] out object o);
    }
    [ComImport, Guid("C8ADBD64-E71E-48A0-A4DE-185C395CD317"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IAudioCaptureClient
    {
        [PreserveSig] int GetBuffer(out IntPtr data, out uint frames, out uint flags, out ulong a, out ulong b);
        [PreserveSig] int ReleaseBuffer(uint frames);
        [PreserveSig] int GetNextPacketSize(out uint frames);
    }

    internal sealed class AudioLevels
    {
        volatile bool run; public volatile bool Paused; Thread th;
        readonly Action<float, float, float> cb;
        public AudioLevels(Action<float, float, float> cb) { this.cb = cb; }
        public void Start() { if (run) return; run = true; th = new Thread(Loop); th.IsBackground = true; th.SetApartmentState(ApartmentState.MTA); th.Start(); }
        public void Stop() { run = false; }

        void Loop()
        {
            while (run)
            {
                try { if (!Paused) Session(); } catch { }
                for (int i = 0; i < 20 && run; i++) Thread.Sleep(100); // device changed or missing: try again
            }
        }

        void Session()
        {
            var en = (IMMDeviceEnumerator)(new MMDeviceEnumerator());
            IMMDevice dev; if (en.GetDefaultAudioEndpoint(0, 1, out dev) != 0) return;
            string id; dev.GetId(out id);
            Guid g = typeof(IAudioClient).GUID; object o; if (dev.Activate(ref g, 23, IntPtr.Zero, out o) != 0) return;
            var ac = (IAudioClient)o; IntPtr fmt; if (ac.GetMixFormat(out fmt) != 0) return;
            int ch = Marshal.ReadInt16(fmt, 2), rate = Marshal.ReadInt32(fmt, 4), bits = Marshal.ReadInt16(fmt, 14);
            int hr = ac.Initialize(0, 0x00020000, 2000000, 0, fmt, IntPtr.Zero); Marshal.FreeCoTaskMem(fmt);
            if (hr != 0 || bits != 32) return;
            g = typeof(IAudioCaptureClient).GUID; if (ac.GetService(ref g, out o) != 0) return;
            var cc = (IAudioCaptureClient)o; if (ac.Start() != 0) return;
            float lp = 0, lp2 = 0; float kL = (float)(1 - Math.Exp(-2 * Math.PI * 160 / rate)), kM = (float)(1 - Math.Exp(-2 * Math.PI * 2200 / rate));
            float[] buf = new float[0]; bool wasZero = true; int check = 0;
            try
            {
                while (run && !Paused)
                {
                    Thread.Sleep(33);
                    if (++check > 150) { check = 0; IMMDevice d2; string i2 = null; if (en.GetDefaultAudioEndpoint(0, 1, out d2) == 0) d2.GetId(out i2); if (i2 != id) return; }
                    double eL = 0, eM = 0, eH = 0; int n = 0; uint pk;
                    if (cc.GetNextPacketSize(out pk) != 0) return;
                    while (pk > 0)
                    {
                        IntPtr p; uint fr, fl; ulong a, b; if (cc.GetBuffer(out p, out fr, out fl, out a, out b) != 0) return;
                        int c = (int)fr * ch; if (buf.Length < c) buf = new float[c];
                        if ((fl & 2) == 0)
                        {
                            Marshal.Copy(p, buf, 0, c);
                            for (int i = 0; i < c; i += ch)
                            {
                                float x = buf[i]; lp += (x - lp) * kL; lp2 += (x - lp2) * kM;
                                float m = lp2 - lp, h = x - lp2; eL += lp * lp; eM += m * m; eH += h * h; n++;
                            }
                        }
                        cc.ReleaseBuffer(fr); if (cc.GetNextPacketSize(out pk) != 0) return;
                    }
                    float L = 0, M = 0, H = 0;
                    if (n > 0) { L = Lv(eL / n, 1f); M = Lv(eM / n, 1f); H = Lv(eH / n, 2.4f); }
                    bool zero = L + M + H < .01f; if (zero && wasZero) continue; wasZero = zero; cb(L, M, H);
                }
            }
            finally { ac.Stop(); Marshal.ReleaseComObject(cc); Marshal.ReleaseComObject(ac); }
        }
        static float Lv(double e, float g) { double db = 10 * Math.Log10(e * g * g + 1e-10); return (float)Math.Max(0, Math.Min(1, (db + 48) / 40)); }
    }
}
