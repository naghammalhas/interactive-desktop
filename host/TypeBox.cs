// A small text field that appears exactly over the paper drawn in the world.
// The world itself lives behind the icons and cannot take the keyboard, so typing happens here.
using System;
using System.Drawing;
using System.Windows.Forms;

namespace InteractiveDesktop
{
    internal sealed class TypeBox : Form
    {
        readonly TextBox box = new TextBox(); bool done;
        public event Action<string, bool> Finished; // text, accepted
        public TypeBox(Rectangle r, string value, bool multi, bool rtl, Color back, Color fore, string font, float px)
        {
            FormBorderStyle = FormBorderStyle.None; ShowInTaskbar = false; StartPosition = FormStartPosition.Manual; TopMost = true; AutoScaleMode = AutoScaleMode.None;
            BackColor = back; Bounds = r; Text = "Interactive Desktop";
            box.BorderStyle = BorderStyle.None; box.Multiline = multi; box.WordWrap = true; box.BackColor = back; box.ForeColor = fore; box.MaxLength = multi ? 6000 : 160;
            box.RightToLeft = rtl ? RightToLeft.Yes : RightToLeft.No; box.Font = new Font(font, px, FontStyle.Regular, GraphicsUnit.Pixel); box.Text = value; Controls.Add(box);
            int pad = 8; if (multi) box.SetBounds(pad, pad, r.Width - 2 * pad, r.Height - 2 * pad); else box.SetBounds(pad, Math.Max(0, (r.Height - box.PreferredHeight) / 2), r.Width - 2 * pad, box.PreferredHeight);
            box.KeyDown += delegate(object s, KeyEventArgs e)
            {
                if (e.KeyCode == Keys.Escape) { e.SuppressKeyPress = true; End(false); }
                else if (e.KeyCode == Keys.Enter && (!multi || e.Control)) { e.SuppressKeyPress = true; End(true); }
                else if (e.KeyCode == Keys.A && e.Control) { box.SelectAll(); e.SuppressKeyPress = true; }
            };
            Deactivate += delegate { End(true); };
            Shown += delegate { Activate(); Native.SetForegroundWindow(Handle); box.Focus(); box.SelectionStart = box.TextLength; };
        }
        protected override CreateParams CreateParams { get { CreateParams c = base.CreateParams; c.ExStyle |= 0x80; return c; } } // not in Alt+Tab
        void End(bool ok) { if (done) return; done = true; string t = box.Text; if (Finished != null) Finished(t, ok); BeginInvoke(new Action(Close)); }
    }
}
