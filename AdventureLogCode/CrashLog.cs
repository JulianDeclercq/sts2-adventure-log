using Godot;

namespace AdventureLog.AdventureLogCode;

/// <summary>
/// Exceptions that kill the process (thrown on a thread outside Godot's callbacks) are
/// printed by .NET to stderr only, which Steam doesn't save, so they never reach godot.log (#36).
/// This writes them to user://AdventureLog/crash.log, appended and on disk before the process ends.
/// Stack overflows and native crashes can't be caught here.
/// </summary>
internal static class CrashLog
{
    private const long MaxBytes = 1024 * 1024;
    private static string? _path;
    private static string _version = "?";

    public static void Install()
    {
        try
        {
            // Resolved now, on the main thread: the handler may run on any thread mid-crash.
            _path = ProjectSettings.GlobalizePath($"user://{MainFile.ModId}/crash.log");
            _version = ReadManifestVersion();
            AppDomain.CurrentDomain.UnhandledException += OnUnhandledException;
        }
        catch (Exception e)
        {
            GD.PrintErr($"[{MainFile.ModId}] Crash log setup failed: {e.Message}");
        }
    }

    // The assembly version is always 1.0.0.0; the manifest next to the DLL has the real one.
    private static string ReadManifestVersion()
    {
        try
        {
            var dir = Path.GetDirectoryName(typeof(CrashLog).Assembly.Location);
            var manifest = Path.Combine(dir ?? "", $"{MainFile.ModId}.json");
            using var doc = System.Text.Json.JsonDocument.Parse(File.ReadAllText(manifest));
            return doc.RootElement.GetProperty("version").GetString() ?? "?";
        }
        catch
        {
            return "?";
        }
    }

    private static void OnUnhandledException(object sender, UnhandledExceptionEventArgs args)
    {
        var text = args.ExceptionObject?.ToString() ?? "(no exception object)";
        var entry =
            $"==== {DateTime.Now:yyyy-MM-dd HH:mm:ss} | {MainFile.ModId} {_version} | " +
            $"terminating={args.IsTerminating} | thread={System.Environment.CurrentManagedThreadId} | " +
            $"mod in stack={text.Contains(MainFile.ModId)}\n{text}\n\n";

        try
        {
            Directory.CreateDirectory(Path.GetDirectoryName(_path!)!);
            if (File.Exists(_path) && new FileInfo(_path!).Length > MaxBytes)
                File.Move(_path!, _path + ".old", overwrite: true);
            File.AppendAllText(_path!, entry);
        }
        catch
        {
            // Nothing left to report to; stderr still gets .NET's own message.
        }

        try
        {
            GD.PrintErr($"[{MainFile.ModId}] Fatal unhandled exception, also saved to {_path}:\n{text}");
        }
        catch
        {
            // Godot may already be unusable from this thread.
        }
    }
}
