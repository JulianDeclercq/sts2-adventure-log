param([int]$X, [int]$Y)
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class S2C {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
}
'@
[void][S2C]::SetProcessDPIAware()
$p = Get-Process SlayTheSpire2 | Where-Object MainWindowHandle -ne 0 | Select-Object -First 1
[void][S2C]::SetForegroundWindow($p.MainWindowHandle); Start-Sleep -Milliseconds 400
[void][S2C]::SetCursorPos($X, $Y); Start-Sleep -Milliseconds 150
[S2C]::mouse_event(0x02,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 80; [S2C]::mouse_event(0x04,0,0,0,[UIntPtr]::Zero)
"clicked $X,$Y"
