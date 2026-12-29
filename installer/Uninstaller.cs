using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using Microsoft.Win32;

namespace PrepPulse.Setup;

internal static class Uninstaller
{
    public static string GetFolderName(string variant) => variant switch
    {
        "interview" => "PrepPulseInterview",
        "lite" => "PrepPulseLite",
        _ => "PrepPulseCompanion",
    };

    public static string GetDisplayName(string variant) => variant switch
    {
        "interview" => "PrepPulse Interview Coach",
        "lite" => "PrepPulse Lite",
        _ => "PrepPulse Study Companion",
    };

    public static void CreateDesktopShortcut(string shortcutName, string targetPath, string arguments, string workingDir, string description)
    {
        try
        {
            var desktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
            var lnkPath = Path.Combine(desktop, $"{shortcutName}.lnk");
            var shellType = Type.GetTypeFromProgID("WScript.Shell");
            if (shellType is null) return;
            dynamic shell = Activator.CreateInstance(shellType)!;
            dynamic lnk = shell.CreateShortcut(lnkPath);
            lnk.TargetPath = targetPath;
            lnk.Arguments = arguments;
            lnk.WorkingDirectory = workingDir;
            lnk.Description = description;
            lnk.Save();
            Marshal.FinalReleaseComObject(lnk);
            Marshal.FinalReleaseComObject(shell);
        }
        catch
        {
            // Shortcut creation is best-effort and never blocks install
        }
    }

    public static bool IsWebView2Installed()
    {
        const string keyPath = @"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}";
        const string userKey = @"Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}";
        using var k1 = Registry.LocalMachine.OpenSubKey(keyPath);
        if (k1?.GetValue("pv") is string v1 && !string.IsNullOrWhiteSpace(v1)) return true;
        using var k2 = Registry.CurrentUser.OpenSubKey(userKey);
        if (k2?.GetValue("pv") is string v2 && !string.IsNullOrWhiteSpace(v2)) return true;
        return false;
    }

    public static void RegisterArpEntry(string variant, string installDir, string exePath, string setupExePath)
    {
        using var key = Registry.CurrentUser.CreateSubKey(
            $@"Software\Microsoft\Windows\CurrentVersion\Uninstall\PrepPulse-{variant}");
        if (key is null) return;

        key.SetValue("DisplayName", GetDisplayName(variant));
        key.SetValue("DisplayVersion", "1.0.0");
        key.SetValue("Publisher", "PrepPulse");
        key.SetValue("InstallLocation", installDir);
        key.SetValue("DisplayIcon", $"\"{exePath}\",0");
        key.SetValue("UninstallString", $"\"{setupExePath}\" --uninstall --variant {variant}");
        key.SetValue("NoModify", 1, RegistryValueKind.DWord);
        key.SetValue("NoRepair", 1, RegistryValueKind.DWord);
    }

    public static void RunInteractive(string variant)
    {
        var displayName = GetDisplayName(variant);
        var confirm = MessageBox.Show(
            $"Remove {displayName} and its desktop shortcut?",
            $"Uninstall {displayName}",
            MessageBoxButtons.YesNo,
            MessageBoxIcon.Question);

        if (confirm != DialogResult.Yes) return;

        var wipeData = MessageBox.Show(
            "Also erase saved local data in %APPDATA%\\PrepPulse\n(settings, DPAPI-encrypted API keys, and chat history)?\n\nChoose No to keep your preferences for future reinstalls.",
            "Erase Shared Local Data?",
            MessageBoxButtons.YesNo,
            MessageBoxIcon.Warning);

        var appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
        var installDir = Path.Combine(appData, GetFolderName(variant));
        var sharedDir = Path.Combine(appData, "PrepPulse");
        var desktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
        var shortcut = Path.Combine(desktop, $"{displayName}.lnk");
        var startupBat = Path.Combine(appData, "Microsoft", "Windows", "Start Menu", "Programs", "Startup", "PrepPulse.bat");

        try
        {
            if (File.Exists(shortcut)) File.Delete(shortcut);
            if (Directory.Exists(installDir)) Directory.Delete(installDir, recursive: true);
            Registry.CurrentUser.DeleteSubKeyTree(
                $@"Software\Microsoft\Windows\CurrentVersion\Uninstall\PrepPulse-{variant}",
                throwOnMissingSubKey: false);

            if (wipeData == DialogResult.Yes)
            {
                if (File.Exists(startupBat)) File.Delete(startupBat);
                if (Directory.Exists(sharedDir)) Directory.Delete(sharedDir, recursive: true);
                using var runKey = Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Run", writable: true);
                runKey?.DeleteValue("PrepPulse", throwOnMissingValue: false);
            }

            MessageBox.Show(
                wipeData == DialogResult.Yes
                    ? $"{displayName} and all local PrepPulse data have been removed cleanly."
                    : $"{displayName} has been removed cleanly. Shared data in %APPDATA%\\PrepPulse was kept.",
                "Uninstall Complete",
                MessageBoxButtons.OK,
                MessageBoxIcon.Information);
        }
        catch (Exception ex)
        {
            MessageBox.Show($"Could not finish uninstall: {ex.Message}", "Uninstall Error",
                MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
}
