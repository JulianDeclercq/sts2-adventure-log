using System.Runtime.InteropServices;
using Godot;

namespace AdventureLog.AdventureLogCode;

/// <summary>
/// MonoMod (inside Harmony) loads a native helper on Linux that uses _Unwind_* from
/// libgcc_s without declaring it as a dependency. If nothing else made those symbols
/// global, every patch fails with "undefined symbol: _Unwind_RaiseException" (#36).
/// Only then is libgcc_s loaded globally, so working setups are left alone.
/// NativeLibrary.Load uses RTLD_LOCAL, so dlopen has to be called directly.
/// </summary>
internal static class LinuxCompat
{
    private const int RtldNow = 0x2;
    private const int RtldGlobal = 0x100;
    private const string UnwindSymbol = "_Unwind_RaiseException";

    public static void EnsureUnwinder()
    {
        if (!OperatingSystem.IsLinux()) return;

        try
        {
            // dlopen/dlsym live in libdl before glibc 2.34 and in libc from then on.
            if (!NativeLibrary.TryLoad("libdl.so.2", out var lib))
                lib = NativeLibrary.Load("libc.so.6");
            var dlsym = Marshal.GetDelegateForFunctionPointer<DlsymFn>(NativeLibrary.GetExport(lib, "dlsym"));
            var dlopen = Marshal.GetDelegateForFunctionPointer<DlopenFn>(NativeLibrary.GetExport(lib, "dlopen"));

            // A null handle is RTLD_DEFAULT: the global scope the helper resolves against.
            if (dlsym(IntPtr.Zero, UnwindSymbol) != IntPtr.Zero)
            {
                GD.Print($"[{MainFile.ModId}] Unwinder already available, libgcc_s preload skipped.");
                return;
            }

            dlopen("libgcc_s.so.1", RtldNow | RtldGlobal);
            var ok = dlsym(IntPtr.Zero, UnwindSymbol) != IntPtr.Zero;
            GD.Print($"[{MainFile.ModId}] Unwinder was missing, libgcc_s preload {(ok ? "fixed it" : "did not help")}.");
        }
        catch (Exception e)
        {
            GD.PrintErr($"[{MainFile.ModId}] Unwinder check failed: {e.Message}");
        }
    }

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr DlsymFn(IntPtr handle, [MarshalAs(UnmanagedType.LPUTF8Str)] string symbol);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr DlopenFn([MarshalAs(UnmanagedType.LPUTF8Str)] string fileName, int flags);
}
