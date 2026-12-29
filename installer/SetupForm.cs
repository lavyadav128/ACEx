using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.IO.Compression;
using System.Net.Http;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace PrepPulse.Setup;

/// <summary>
/// DPI-safe dark-slate & orange Windows Setup Wizard popup for PrepPulse.
/// - Zero layout clipping across 100%-200% Windows display scaling (TableLayoutPanel + Dock).
/// - Standard user install (asInvoker — zero elevation or Defender tampering).
/// - Requires HTTPS for remote URLs; allows http://localhost / 127.0.0.1 for local dev.
/// - Enforces mandatory 64-hex SHA-256 verification before installing.
/// - Supports both compiled .exe payloads and zipped desktop bundles (.zip -> main.py).
/// </summary>
public sealed class SetupForm : Form
{
    private static readonly Color BgOuter = Color.FromArgb(6, 10, 18);
    private static readonly Color BgBar = Color.FromArgb(10, 15, 25);
    private static readonly Color BgCard = Color.FromArgb(14, 21, 34);
    private static readonly Color BgCardSel = Color.FromArgb(22, 32, 48);
    private static readonly Color Accent = Color.FromArgb(242, 97, 25);
    private static readonly Color AccentHover = Color.FromArgb(255, 120, 52);
    private static readonly Color BorderDim = Color.FromArgb(40, 52, 72);
    private static readonly Color TextHi = Color.FromArgb(244, 247, 252);
    private static readonly Color TextMid = Color.FromArgb(148, 163, 184);
    private static readonly Color OkGreen = Color.FromArgb(52, 211, 153);
    private static readonly Color ErrRed = Color.FromArgb(248, 113, 113);

    private readonly string _manifestUrl =
        Environment.GetEnvironmentVariable("PREPPULSE_MANIFEST_URL")
        ?? "http://localhost:3000/downloads/release.json";

    private string _selectedVariant = "companion";
    private int _currentStep;
    private readonly string[] _steps = ["Setup", "Verify", "Download", "Install", "Launch"];

    private readonly Panel _selectorView = new() { Dock = DockStyle.Fill, BackColor = BgOuter, Padding = new Padding(32, 18, 32, 20) };
    private readonly Panel _progressView = new() { Dock = DockStyle.Fill, Visible = false, BackColor = BgOuter, Padding = new Padding(32, 18, 32, 20) };
    private readonly Panel _cardCompanion = new() { Dock = DockStyle.Fill, Margin = new Padding(0, 0, 8, 0) };
    private readonly Panel _cardLite = new() { Dock = DockStyle.Fill, Margin = new Padding(6, 0, 6, 0) };
    private readonly Panel _cardInterview = new() { Dock = DockStyle.Fill, Margin = new Padding(8, 0, 0, 0) };
    private readonly Panel _stepper = new() { Dock = DockStyle.Fill, BackColor = BgOuter };
    private readonly Panel _progTrack = new() { Dock = DockStyle.Fill, BackColor = BorderDim };
    private readonly Panel _progFill = new() { Dock = DockStyle.Left, Width = 0, BackColor = Accent };
    private readonly Label _statusLabel = new() { AutoSize = false, Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleLeft };
    private readonly Label _pctLabel = new() { AutoSize = false, Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleRight };
    private readonly Label _subLabel = new() { AutoSize = false, Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleLeft };
    private readonly TextBox _logBox = new();
    private readonly Button _closeBtn = new();

    public SetupForm()
    {
        Text = "PrepPulse Setup";
        AutoScaleMode = AutoScaleMode.None;
        ClientSize = new Size(980, 580);
        MinimumSize = new Size(920, 540);
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.None;
        BackColor = BgOuter;
        ForeColor = TextHi;
        Font = new Font("Segoe UI", 9.5f);
        DoubleBuffered = true;

        var root = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 2, ColumnCount = 1, BackColor = BgOuter };
        root.RowStyles.Add(new RowStyle(SizeType.Absolute, 42));
        root.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

        var contentHost = new Panel { Dock = DockStyle.Fill, BackColor = BgOuter };
        BuildSelectorView();
        BuildProgressView();
        contentHost.Controls.Add(_selectorView);
        contentHost.Controls.Add(_progressView);

        root.Controls.Add(BuildTitleBar(), 0, 0);
        root.Controls.Add(contentHost, 0, 1);
        Controls.Add(root);
    }

    private Control BuildTitleBar()
    {
        var bar = new Panel { Dock = DockStyle.Fill, BackColor = BgBar };
        var title = new Label
        {
            Text = "   PrepPulse Setup  ·  Verified Installer",
            ForeColor = TextMid,
            Font = new Font("Segoe UI Semibold", 9.5f),
            Dock = DockStyle.Fill,
            TextAlign = ContentAlignment.MiddleLeft
        };
        var xBtn = new Button
        {
            Text = "✕",
            Width = 46,
            Dock = DockStyle.Right,
            FlatStyle = FlatStyle.Flat,
            ForeColor = TextMid,
            BackColor = Color.Transparent,
            Cursor = Cursors.Hand
        };
        xBtn.FlatAppearance.BorderSize = 0;
        xBtn.Click += (_, _) => Close();

        bool dragging = false;
        Point dragStart = Point.Empty;
        void Down(object? _, MouseEventArgs e) { if (e.Button == MouseButtons.Left) { dragging = true; dragStart = e.Location; } }
        void MoveWin(object? _, MouseEventArgs e) { if (dragging) Location = new Point(Left + e.X - dragStart.X, Top + e.Y - dragStart.Y); }
        void Up(object? _, MouseEventArgs e) => dragging = false;
        bar.MouseDown += Down; bar.MouseMove += MoveWin; bar.MouseUp += Up;
        title.MouseDown += Down; title.MouseMove += MoveWin; title.MouseUp += Up;

        bar.Controls.Add(title);
        bar.Controls.Add(xBtn);
        return bar;
    }

    private void BuildSelectorView()
    {
        var grid = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 5, ColumnCount = 1, BackColor = BgOuter };
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 54));
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 32));
        grid.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 62));
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 28));

        var heading = new Label
        {
            Text = "Choose your edition",
            Font = new Font("Segoe UI Semibold", 20f, FontStyle.Bold),
            ForeColor = TextHi,
            Dock = DockStyle.Fill,
            TextAlign = ContentAlignment.BottomLeft
        };
        var sub = new Label
        {
            Text = "Standard user install · SHA-256 verified · Respects Windows Security",
            ForeColor = TextMid,
            Dock = DockStyle.Fill,
            TextAlign = ContentAlignment.TopLeft
        };

        var cards = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 1, ColumnCount = 3, Margin = new Padding(0, 14, 0, 18) };
        cards.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 33.34f));
        cards.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 33.33f));
        cards.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 33.33f));

        SetupCard(_cardCompanion, "companion", "C", "PrepPulse", "Full Study Companion",
            ["Frameless floating study UI", "14 AI providers + Codex + Ollama", "DPAPI-encrypted local API keys", "Screenshot hints & custom hotkeys"]);
        SetupCard(_cardLite, "lite", "L", "PrepPulse Lite", "Lightweight Quick Study",
            ["Fast startup & low memory", "Shared PrepPulse account", "Compact rounded study view", "On-demand screenshot hints"]);
        SetupCard(_cardInterview, "interview", "I", "Interview Coach", "Resume-grounded mock coach",
            ["Mock rounds from your resume", "12 languages + STAR feedback", "5 STT providers (incl. free)", "Standalone, on-demand launch"]);

        cards.Controls.Add(_cardCompanion, 0, 0);
        cards.Controls.Add(_cardLite, 1, 0);
        cards.Controls.Add(_cardInterview, 2, 0);

        var goBtn = new Button
        {
            Text = "Continue with Download",
            Dock = DockStyle.Fill,
            Margin = new Padding(0, 4, 0, 6),
            BackColor = Accent,
            ForeColor = Color.White,
            FlatStyle = FlatStyle.Flat,
            Font = new Font("Segoe UI Semibold", 11f, FontStyle.Bold),
            Cursor = Cursors.Hand
        };
        goBtn.FlatAppearance.BorderSize = 0;
        goBtn.MouseEnter += (_, _) => goBtn.BackColor = AccentHover;
        goBtn.MouseLeave += (_, _) => goBtn.BackColor = Accent;
        goBtn.Click += async (_, _) => await StartInstallAsync();

        var foot = new Label
        {
            Text = $"Manifest: {_manifestUrl}",
            ForeColor = TextMid,
            Font = new Font("Consolas", 8f),
            Dock = DockStyle.Fill,
            TextAlign = ContentAlignment.MiddleCenter
        };

        grid.Controls.Add(heading, 0, 0);
        grid.Controls.Add(sub, 0, 1);
        grid.Controls.Add(cards, 0, 2);
        grid.Controls.Add(goBtn, 0, 3);
        grid.Controls.Add(foot, 0, 4);
        _selectorView.Controls.Add(grid);
    }

    private void SetupCard(Panel card, string key, string badge, string title, string subtitle, string[] feats)
    {
        card.Cursor = Cursors.Hand;
        card.Click += (_, _) =>
        {
            _selectedVariant = key;
            _cardCompanion.Invalidate();
            _cardLite.Invalidate();
            _cardInterview.Invalidate();
        };
        card.Paint += (_, e) =>
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            bool sel = _selectedVariant == key;
            var rect = new Rectangle(1, 1, card.Width - 3, card.Height - 3);
            using var path = RoundedRect(rect, 12);
            using var fill = new SolidBrush(sel ? BgCardSel : BgCard);
            using var pen = new Pen(sel ? Accent : BorderDim, sel ? 2f : 1f);
            g.FillPath(fill, path);
            g.DrawPath(pen, path);

            using var bBrush = new SolidBrush(sel ? Accent : BorderDim);
            g.FillEllipse(bBrush, 22, 22, 34, 34);
            using var bFont = new Font("Segoe UI", 11.5f, FontStyle.Bold);
            var bSz = g.MeasureString(badge, bFont);
            g.DrawString(badge, bFont, Brushes.White, 22 + (34 - bSz.Width) / 2, 22 + (34 - bSz.Height) / 2);

            using var tFont = new Font("Segoe UI Semibold", 10.5f, FontStyle.Bold);
            using var sFont = new Font("Segoe UI", 7.8f);
            using var fFont = new Font("Segoe UI", 8.2f);
            g.DrawString(title, tFont, new SolidBrush(TextHi), new RectangleF(64, 18, card.Width - 76, 26));
            g.DrawString(subtitle, sFont, new SolidBrush(TextMid), new RectangleF(64, 46, card.Width - 76, 30));

            int fy = 88;
            foreach (var f in feats)
            {
                g.DrawString("✓  " + f, fFont, new SolidBrush(sel ? TextHi : TextMid), new RectangleF(20, fy, card.Width - 36, 34));
                fy += 38;
            }
        };
    }

    private void BuildProgressView()
    {
        var grid = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 6, ColumnCount = 1, BackColor = BgOuter };
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 68));
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 36));
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 24));
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 14));
        grid.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 48));

        _stepper.Paint += (_, e) =>
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            int count = _steps.Length;
            int margin = 52;
            int span = Math.Max(100, _stepper.Width - margin * 2);
            for (int i = 0; i < count; i++)
            {
                int cx = margin + (span * i) / (count - 1);
                if (i < count - 1)
                {
                    int nx = margin + (span * (i + 1)) / (count - 1);
                    using var linePen = new Pen(i < _currentStep ? OkGreen : BorderDim, 2f);
                    g.DrawLine(linePen, cx + 14, 18, nx - 14, 18);
                }
                Color c = i < _currentStep ? OkGreen : i == _currentStep ? Accent : BorderDim;
                using var fill = new SolidBrush(c);
                g.FillEllipse(fill, cx - 12, 6, 24, 24);
                using var lblFont = new Font("Segoe UI", 8.5f, i == _currentStep ? FontStyle.Bold : FontStyle.Regular);
                var sz = g.MeasureString(_steps[i], lblFont);
                g.DrawString(_steps[i], lblFont, new SolidBrush(i <= _currentStep ? TextHi : TextMid), cx - sz.Width / 2, 36);
            }
        };

        var titleRow = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 1, ColumnCount = 2, Margin = new Padding(0, 6, 0, 0) };
        titleRow.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 80));
        titleRow.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 20));
        _statusLabel.Text = "Starting setup...";
        _statusLabel.Font = new Font("Segoe UI Semibold", 12.5f, FontStyle.Bold);
        _statusLabel.ForeColor = TextHi;
        _pctLabel.Text = "0%";
        _pctLabel.Font = new Font("Segoe UI Semibold", 12.5f, FontStyle.Bold);
        _pctLabel.ForeColor = Accent;
        titleRow.Controls.Add(_statusLabel, 0, 0);
        titleRow.Controls.Add(_pctLabel, 1, 0);

        _subLabel.Text = "Connecting to manifest server...";
        _subLabel.ForeColor = TextMid;
        _subLabel.Font = new Font("Segoe UI", 8.5f);

        _progTrack.Margin = new Padding(0, 2, 0, 4);
        _progTrack.Controls.Add(_progFill);

        _logBox.Dock = DockStyle.Fill;
        _logBox.Margin = new Padding(0, 10, 0, 10);
        _logBox.Multiline = true;
        _logBox.ReadOnly = true;
        _logBox.ScrollBars = ScrollBars.Vertical;
        _logBox.BackColor = BgCard;
        _logBox.ForeColor = TextHi;
        _logBox.BorderStyle = BorderStyle.FixedSingle;
        _logBox.Font = new Font("Consolas", 8.75f);

        var footRow = new Panel { Dock = DockStyle.Fill };
        _closeBtn.Text = "Close";
        _closeBtn.Enabled = false;
        _closeBtn.Width = 140;
        _closeBtn.Dock = DockStyle.Right;
        _closeBtn.BackColor = BgCard;
        _closeBtn.ForeColor = TextHi;
        _closeBtn.FlatStyle = FlatStyle.Flat;
        _closeBtn.Click += (_, _) => Close();
        footRow.Controls.Add(_closeBtn);

        grid.Controls.Add(_stepper, 0, 0);
        grid.Controls.Add(titleRow, 0, 1);
        grid.Controls.Add(_subLabel, 0, 2);
        grid.Controls.Add(_progTrack, 0, 3);
        grid.Controls.Add(_logBox, 0, 4);
        grid.Controls.Add(footRow, 0, 5);
        _progressView.Controls.Add(grid);
    }

    private static bool IsAllowedUrl(string url)
    {
        if (!Uri.TryCreate(url, UriKind.Absolute, out var uri)) return false;
        if (uri.Scheme == "https") return true;
        return uri.Scheme == "http" && (uri.Host == "localhost" || uri.Host == "127.0.0.1");
    }

    private void SetProgress(int step, int pct, string title, string sub)
    {
        _currentStep = step;
        _stepper.Invalidate();
        _statusLabel.Text = title;
        _subLabel.Text = sub;
        _pctLabel.Text = $"{pct}%";
        _progFill.Width = Math.Clamp(_progTrack.Width * pct / 100, 0, Math.Max(0, _progTrack.Width));
    }

    private void Log(string msg) => _logBox.AppendText($"[{DateTime.Now:HH:mm:ss}] {msg}{Environment.NewLine}");

    private static GraphicsPath RoundedRect(Rectangle r, int rad)
    {
        var p = new GraphicsPath();
        int d = rad * 2;
        p.AddArc(r.X, r.Y, d, d, 180, 90);
        p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
        p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
        p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
        p.CloseFigure();
        return p;
    }

    private async Task StartInstallAsync()
    {
        _selectorView.Visible = false;
        _progressView.Visible = true;
        _progressView.BringToFront();

        try
        {
            using var http = new HttpClient { Timeout = TimeSpan.FromMinutes(2) };
            SetProgress(1, 20, "Fetching release manifest...", _manifestUrl);
            Log($"GET {_manifestUrl}");

            if (!IsAllowedUrl(_manifestUrl))
                throw new InvalidOperationException("Manifest URL must use HTTPS (or http://localhost for local testing).");

            var json = await http.GetStringAsync(_manifestUrl);
            using var doc = JsonDocument.Parse(json);
            var node = doc.RootElement.GetProperty("variants").GetProperty(_selectedVariant);

            var displayName = node.GetProperty("displayName").GetString() ?? "PrepPulse";
            var folderName = node.GetProperty("folderName").GetString() ?? Uninstaller.GetFolderName(_selectedVariant);
            var exeName = node.GetProperty("exeName").GetString() ?? "main.py";
            var downloadUrl = node.GetProperty("downloadUrl").GetString() ?? "";
            var expectedHash = (node.GetProperty("sha256").GetString() ?? "").Trim().ToLowerInvariant();

            if (!IsAllowedUrl(downloadUrl))
                throw new InvalidOperationException("Download URL must use HTTPS (or http://localhost for local testing).");
            if (expectedHash.Length != 64)
                throw new InvalidOperationException("Manifest missing valid 64-character SHA-256 checksum.");

            var installDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), folderName);
            Directory.CreateDirectory(installDir);

            SetProgress(2, 50, $"Downloading {displayName}...", downloadUrl);
            Log($"Downloading {downloadUrl}");
            var bytes = await http.GetByteArrayAsync(downloadUrl);

            SetProgress(3, 80, "Verifying SHA-256 checksum...", "Checking integrity before installing");
            var actualHash = Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant();
            if (!string.Equals(actualHash, expectedHash, StringComparison.Ordinal))
                throw new CryptographicException($"SHA-256 mismatch! Expected {expectedHash}, got {actualHash}.");
            Log($"SHA-256 verified: {actualHash[..16]}...");

            if (downloadUrl.EndsWith(".zip", StringComparison.OrdinalIgnoreCase))
            {
                var zipTmp = Path.Combine(installDir, "bundle.zip");
                await File.WriteAllBytesAsync(zipTmp, bytes);
                ZipFile.ExtractToDirectory(zipTmp, installDir, overwriteFiles: true);
                File.Delete(zipTmp);
                Log($"Extracted bundle into {installDir}");
            }
            else
            {
                await File.WriteAllBytesAsync(Path.Combine(installDir, exeName), bytes);
            }

            var targetPath = Path.Combine(installDir, exeName);
            var modeArg = _selectedVariant == "interview" ? "--mode interview" : "--mode study";

            // Write clean install.json metadata (matching structured per-edition manifest)
            var installMeta = new
            {
                edition = _selectedVariant,
                displayName,
                version = "1.0.0",
                exeName,
                installDir,
                installedAtUtc = DateTime.UtcNow.ToString("O"),
                sha256 = actualHash,
                manifestUrl = _manifestUrl,
                security = "Standard user install · SHA-256 verified · DPAPI local keys · Windows Security untouched"
            };
            await File.WriteAllTextAsync(
                Path.Combine(installDir, "install.json"),
                JsonSerializer.Serialize(installMeta, new JsonSerializerOptions { WriteIndented = true }));
            Log("Wrote install.json metadata.");

            Log(Uninstaller.IsWebView2Installed()
                ? "WebView2 Runtime detected (optional; desktop uses native Python UI)."
                : "WebView2 Runtime not installed (not required for PrepPulse desktop).");

            // Create clean desktop shortcut via standard WScript.Shell COM (no hidden VBS / no elevation)
            var shortcutTarget = targetPath.EndsWith(".py", StringComparison.OrdinalIgnoreCase) ? "pythonw.exe" : targetPath;
            var shortcutArgs = targetPath.EndsWith(".py", StringComparison.OrdinalIgnoreCase) ? $"\"{targetPath}\" {modeArg}" : modeArg;
            Uninstaller.CreateDesktopShortcut(displayName, shortcutTarget, shortcutArgs, installDir, $"{displayName} — Study & Mock Interview Companion");
            Log($"Created desktop shortcut: {displayName}.lnk");

            var selfPath = Process.GetCurrentProcess().MainModule?.FileName;
            if (!string.IsNullOrEmpty(selfPath) && File.Exists(selfPath))
            {
                var uninstCopy = Path.Combine(installDir, "PrepPulse-Uninstall.exe");
                File.Copy(selfPath, uninstCopy, overwrite: true);
                Uninstaller.RegisterArpEntry(_selectedVariant, installDir, targetPath, uninstCopy);
                Log("Registered HKCU Add/Remove Programs entry.");
            }

            SetProgress(4, 92, "Launching application...", displayName);
            if (targetPath.EndsWith(".py", StringComparison.OrdinalIgnoreCase))
            {
                try
                {
                    Process.Start(new ProcessStartInfo("pythonw.exe", $"\"{targetPath}\" {modeArg}") { WorkingDirectory = installDir, UseShellExecute = true });
                }
                catch
                {
                    Process.Start(new ProcessStartInfo("python.exe", $"\"{targetPath}\" {modeArg}") { WorkingDirectory = installDir, UseShellExecute = true });
                }
            }
            else
            {
                Process.Start(new ProcessStartInfo(targetPath, modeArg) { WorkingDirectory = installDir, UseShellExecute = true });
            }

            SetProgress(5, 100, "All Set!", $"{displayName} is installed, verified, and running.");
            _statusLabel.ForeColor = OkGreen;
            _pctLabel.ForeColor = OkGreen;
            _progFill.BackColor = OkGreen;
            Log("Setup complete!");
        }
        catch (Exception ex)
        {
            _statusLabel.Text = "Setup stopped safely";
            _statusLabel.ForeColor = ErrRed;
            _pctLabel.ForeColor = ErrRed;
            Log($"ERROR: {ex.Message}");
            Log("Make sure `npm run dev` is running at http://localhost:3000 (or set PREPPULSE_MANIFEST_URL to your HTTPS host).");
        }
        finally
        {
            _closeBtn.Enabled = true;
        }
    }
}
