# Captura solo la ventana del proceso indicado, aunque este tapada.
param([int]$Id,[string]$Salida)
Add-Type -AssemblyName System.Drawing
Add-Type 'using System; using System.Runtime.InteropServices; public class V { [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Rr,B; } [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r); [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f); }'
$p=Get-Process -Id $Id; $r=New-Object V+R; [V]::GetWindowRect($p.MainWindowHandle,[ref]$r)|Out-Null
$bmp=New-Object Drawing.Bitmap ($r.Rr-$r.L),($r.B-$r.T); $g=[Drawing.Graphics]::FromImage($bmp); $dc=$g.GetHdc(); [V]::PrintWindow($p.MainWindowHandle,$dc,2)|Out-Null; $g.ReleaseHdc($dc); $bmp.Save($Salida); "captura $($bmp.Width)x$($bmp.Height): $Salida"
