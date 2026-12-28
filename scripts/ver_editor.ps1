# Abre un mapa de prueba en el editor con una carpeta aislada, captura su ventana y lo cierra.
param([string]$Mapa, [int]$Espera = 8)
$b='C:\Users\Ruben\ets2-mcp\data\ba11'; $h="$b\Euro Truck Simulator 2"; $log="$h\editor.log.txt"
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class W { [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Rr,B; }
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f); }
'@
$env:SteamAppId='227300'; $env:SteamGameId='227300'   # evita que Steam lo relance sin -homedir
$exe='C:\Program Files (x86)\Steam\steamapps\common\Euro Truck Simulator 2\bin\win_x64\eurotrucks2.exe'
$t=Get-Date
$p=Start-Process $exe -WorkingDirectory (Split-Path $exe) -PassThru -ArgumentList '-homedir',$b,'-noworkshop','-force_mods','-unlimitedlog','-nointro','-edit',$Mapa
while(((Get-Date)-$t).TotalSeconds -lt 100 -and -not $p.HasExited){ Start-Sleep 2
  if((Get-Item $log).LastWriteTime -gt $t -and (Select-String -Path $log -Pattern "Sectors' trees finished" -Quiet)){break} }
Start-Sleep $Espera; $p.Refresh()
if($p.HasExited){ "salio con codigo $($p.ExitCode)" } else {
  $r=New-Object W+R; [W]::GetWindowRect($p.MainWindowHandle,[ref]$r)|Out-Null
  $bmp=New-Object Drawing.Bitmap ($r.Rr-$r.L),($r.B-$r.T); $g=[Drawing.Graphics]::FromImage($bmp); $dc=$g.GetHdc(); [W]::PrintWindow($p.MainWindowHandle,$dc,2)|Out-Null; $g.ReleaseHdc($dc);   # solo esta ventana, aunque este tapada
  $bmp.Save("$b\$Mapa.png")
  Stop-Process -Id $p.Id -Force; Start-Sleep 2 }
"$Mapa : $([int]((Get-Date)-$t).TotalSeconds) s"
Select-String -Path $log -Pattern '<ERROR>' | Where-Object { $_.Line -notmatch '/home/editor/' } | ForEach-Object Line
