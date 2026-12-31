using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Windows.Forms;

namespace PrepPulse.Setup;

internal static class Program
{
    private static string ResolveDefaultVariant()
    {
        var meta = Assembly.GetExecutingAssembly()
            .GetCustomAttributes<AssemblyMetadataAttribute>()
            .FirstOrDefault(a => a.Key == "DefaultVariant")?.Value;
        if (!string.IsNullOrWhiteSpace(meta))
        {
            var m = meta.Trim().ToLowerInvariant();
            if (m == "interview" || m == "companion") return m;
        }
        var varFile = Path.Combine(AppContext.BaseDirectory, "variant.txt");
        if (File.Exists(varFile))
        {
            var f = File.ReadAllText(varFile).Trim().ToLowerInvariant();
            if (f == "interview" || f == "companion") return f;
        }
        return "companion";
    }

    [STAThread]
    static void Main(string[] args)
    {
        ApplicationConfiguration.Initialize();

        var variant = ResolveDefaultVariant();
        for (int i = 0; i < args.Length - 1; i++)
        {
            if (string.Equals(args[i], "--variant", StringComparison.OrdinalIgnoreCase))
            {
                var v = args[i + 1].Trim().ToLowerInvariant();
                variant = v == "interview" ? "interview" : "companion";
            }
        }

        // Standard uninstaller invocation: --uninstall --variant companion|interview
        if (args.Length >= 1 && string.Equals(args[0], "--uninstall", StringComparison.OrdinalIgnoreCase))
        {
            Uninstaller.RunInteractive(variant);
            return;
        }

        // Direct single-edition install & launch (no 3-option picker screen)
        Application.Run(new SetupForm(variant));
    }
}
