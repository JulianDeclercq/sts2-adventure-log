using System.Reflection;
using Godot;
using HarmonyLib;
using MegaCrit.Sts2.Core.Modding;

namespace AdventureLog.AdventureLogCode;

[ModInitializer(nameof(Initialize))]
public partial class MainFile : Node
{
    public const string ModId = "AdventureLog";

    public static void Initialize()
    {
        CrashLog.Install();
        LinuxCompat.EnsureUnwinder();

        // Not PatchAll: it stops at the first failure, so one method changed by a game
        // update would silently take every later patch down with it.
        Harmony harmony = new(ModId);
        var patched = 0;
        var failed = 0;
        foreach (var type in AccessTools.GetTypesFromAssembly(Assembly.GetExecutingAssembly()))
        {
            try
            {
                if (harmony.CreateClassProcessor(type).Patch() is { Count: > 0 }) patched++;
            }
            catch (Exception e)
            {
                failed++;
                GD.PrintErr($"[{ModId}] Patch {type.Name} failed: {e.GetBaseException().Message}");
            }
        }

        GD.Print($"[{ModId}] Adventure Log mod loaded: {patched} patches applied, {failed} failed.");
    }
}
