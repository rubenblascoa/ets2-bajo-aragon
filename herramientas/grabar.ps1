# Captura solo la ventana del juego cada 2 s hasta que se cierre. El nombre de cada foto es la hora real.
param([int]$Id,[string]$Carpeta,[int]$Cada=2000)
Add-Type -AssemblyName System.Drawing
Add-Type 'using System; using System.Runtime.InteropServices; public class V { [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Rr,B; } [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r); [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f); }'
New-Item -ItemType Directory -Force $Carpeta | Out-Null; $n=0
while($p=Get-Process -Id $Id -ErrorAction SilentlyContinue){
  $t=Get-Date
  try { $r=New-Object V+R; [V]::GetWindowRect($p.MainWindowHandle,[ref]$r)|Out-Null
    if($r.Rr-$r.L -gt 800){ $b=New-Object Drawing.Bitmap ($r.Rr-$r.L),($r.B-$r.T); $g=[Drawing.Graphics]::FromImage($b); $dc=$g.GetHdc(); [V]::PrintWindow($p.MainWindowHandle,$dc,2)|Out-Null; $g.ReleaseHdc($dc)
      $b.Save("$Carpeta\$($t.ToString('HHmmss_fff')).jpg",[Drawing.Imaging.ImageFormat]::Jpeg); $g.Dispose(); $b.Dispose(); $n++ } } catch {}
  Start-Sleep -Milliseconds ([Math]::Max(100,$Cada-((Get-Date)-$t).TotalMilliseconds)) }
"juego cerrado; $n capturas"
