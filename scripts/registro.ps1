# Abre el juego dos veces en la carpeta aislada, sin el mod y con el, y compara los errores del registro.
# OCUPA LA PANTALLA unos 2 minutos: avisar antes. No toca los perfiles ni la carpeta de mods de verdad.
param([int]$Max = 120)
. "$PSScriptRoot\entorno.ps1"
Set-Location $Raiz
$scs = "$Raiz\salida\bajo_aragon.scs"; if (-not (Test-Path $scs)) { throw 'falta salida\bajo_aragon.scs: ejecuta antes .\ba11 -SinInstalar' }
if (Get-Process eurotrucks2 -ErrorAction SilentlyContinue) { throw 'el juego ya esta abierto' }
$casa = "$Prueba\Euro Truck Simulator 2"; $mods = "$casa\mod"; $log = "$casa\game.log.txt"
if (Get-ChildItem $mods -Filter 'ba11_*.scs') { throw "hay pruebas antiguas en ${mods}: apartalas antes" }
$dir = "$Raiz\salida\registros"; New-Item -ItemType Directory -Force $dir | Out-Null
$env:SteamAppId = '227300'; $env:SteamGameId = '227300'
$exe = "$Juego\bin\win_x64\eurotrucks2.exe"
foreach ($caso in 'sin', 'con') {
  if ($caso -eq 'con') { Copy-Item $scs "$mods\bajo_aragon.scs" -Force } elseif (Test-Path "$mods\bajo_aragon.scs") { Remove-Item "$mods\bajo_aragon.scs" }
  $t = Get-Date
  $p = Start-Process $exe -WorkingDirectory (Split-Path $exe) -PassThru -ArgumentList '-nosingle','-preview','/map/europe.mbd','-previewconfig','/preview_config/1_run_normally.cfg','-homedir',$Prueba,'-noworkshop','-force_mods','-unlimitedlog','-nointro'
  while (((Get-Date) - $t).TotalSeconds -lt $Max -and -not $p.HasExited) { Start-Sleep 1
    if ((Test-Path $log) -and (Get-Item $log).LastWriteTime -gt $t -and (Select-String $log -Pattern 'save game loaded' -Quiet)) { Start-Sleep 8; break } }
  $solo = $p.HasExited
  if (-not $solo) { Stop-Process -Id $p.Id -Force; $p.WaitForExit() }
  Start-Sleep 2; Copy-Item $log "$dir\${caso}_mod.txt" -Force   # "con.txt" es un nombre reservado de Windows
  "$caso el mod: $([int]((Get-Date) - $t).TotalSeconds) s$(if ($solo) { ' (EL JUEGO SE CERRO SOLO)' })"
}
& $Dotnet $Ba11 registro "$dir\sin_mod.txt" "$dir\con_mod.txt"
exit $LASTEXITCODE
