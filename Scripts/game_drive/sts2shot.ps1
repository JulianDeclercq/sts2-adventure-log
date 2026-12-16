# Bring the StS2 window to front and save the window area to a NEW png; prints the window rect.
param([Parameter(Mandatory)][string]$Out)
if (Test-Path -LiteralPath $Out) { throw "$Out exists" }
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class S2 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
'@
[void][S2]::SetProcessDPIAware()
$p = Get-Process SlayTheSpire2 | Where-Object MainWindowHandle -ne 0 | Select-Object -First 1
$h = $p.MainWindowHandle; [void][S2]::SetForegroundWindow($h); Start-Sleep -Milliseconds 500
$r = New-Object S2+RECT; [void][S2]::GetWindowRect($h, [ref]$r)
$w = $r.R - $r.L; $hh = $r.B - $r.T
$bmp = New-Object System.Drawing.Bitmap $w, $hh
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
"rect L=$($r.L) T=$($r.T) W=$w H=$hh"
