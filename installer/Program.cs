using System;
using System.Windows.Forms;

namespace PrepPulse.Setup;

internal static class Program
{
    [STAThread]
    static void Main(string[] args)
    {
        ApplicationConfiguration.Initialize();

        // Standard uninstaller invocation: PrepPulse-Setup.exe --uninstall --variant companion|interview
        if (args.Length >= 1 && string.Equals(args[0], "--uninstall", StringComparison.OrdinalIgnoreCase))
        {
            var variant = "companion";
            for (int i = 1; i < args.Length - 1; i++)
            {
                if (string.Equals(args[i], "--variant", StringComparison.OrdinalIgnoreCase))
                    variant = args[i + 1].Trim().ToLowerInvariant();
            }
            Uninstaller.RunInteractive(variant);
            return;
        }

        Application.Run(new SetupForm());
    }
}
