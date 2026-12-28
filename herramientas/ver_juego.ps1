# Arranca el JUEGO (no el editor) dentro de un mapa de prueba, en una carpeta aislada, y captura solo su ventana.
param([string]$Mapa='ba11_reloj',[int]$Max=80)
$b='C:\Users\Ruben\ets2-mcp\data\ba11juego'; $h="$b\Euro Truck Simulator 2"; $log="$h\game.log.txt"
$env:SteamAppId='227300'; $env:SteamGameId='227300'
$exe='C:\Program Files (x86)\Steam\steamapps\common\Euro Truck Simulator 2\bin\win_x64\eurotrucks2.exe'
$t=Get-Date
$p=Start-Process $exe -WorkingDirectory (Split-Path $exe) -PassThru -ArgumentList '-nosingle','-preview',"/map/$Mapa.mbd",'-previewconfig','/preview_config/1_run_normally.cfg','-homedir',$b,'-noworkshop','-force_mods','-unlimitedlog','-nointro'
$p.Id | Out-File "$b\pid.txt" -Encoding ascii
while(((Get-Date)-$t).TotalSeconds -lt $Max -and -not $p.HasExited){ Start-Sleep 2; if((Test-Path $log) -and (Get-Item $log).LastWriteTime -gt $t -and (Select-String $log -Pattern 'Map loaded' -Quiet)){Start-Sleep 12;break} }
"$Mapa $([int]((Get-Date)-$t).TotalSeconds) s; pid $($p.Id); terminado=$($p.HasExited)"
& "$PSScriptRoot\captura.ps1" -Id $p.Id -Salida "$b\juego.png"
if(Test-Path $log){ Select-String $log -Pattern '<ERROR>|Map loaded|preview|\[mods\] Active' | Select-Object -Last 25 | ForEach-Object Line }
