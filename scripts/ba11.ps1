# Compila, prueba, genera, valida, empaqueta e instala el mod. Si un paso falla, no se instala nada.
# Uso: .\ba11            todo
#      .\ba11 -SinInstalar   se queda en salida\bajo_aragon.scs
param([switch]$SinInstalar)
. "$PSScriptRoot\entorno.ps1"
Set-Location $Raiz
$inicio = Get-Date
function Paso([string]$Nombre, [scriptblock]$Que) {
  Write-Host "== $Nombre" -ForegroundColor Cyan
  & $Que
  if ($LASTEXITCODE -ne 0) { Write-Host "FALLO en: $Nombre. No se ha instalado nada." -ForegroundColor Red; exit 1 }
}
# Pasos que no dependen entre si, a la vez. Se espera a todos y se ensena lo que dice cada uno; si falla alguno, se para
function Juntos([hashtable[]]$Pasos) {
  $v = foreach ($p in $Pasos) {
    Write-Host "== $($p.Nombre) (a la vez)" -ForegroundColor Cyan
    $sal = if ($p.Salida) { "$Raiz\salida\$($p.Salida)" } else { [IO.Path]::GetTempFileName() }
    $err = [IO.Path]::GetTempFileName(); $pr = Start-Process $p.Con -ArgumentList $p.Arg -NoNewWindow -PassThru -RedirectStandardOutput $sal -RedirectStandardError $err; $null = $pr.Handle
    @{ P = $pr; N = $p.Nombre; S = $sal; E = $err; Ver = -not $p.Salida }
  }
  $mal = $false
  foreach ($x in $v) {
    $x.P.WaitForExit(); if ($x.Ver) { Get-Content $x.S -Encoding UTF8 | Write-Host }
    if ($x.P.ExitCode -ne 0) { Get-Content $x.E -Encoding UTF8 | Write-Host; Write-Host "FALLO en: $($x.N). No se ha instalado nada." -ForegroundColor Red; $mal = $true }
    Remove-Item $x.E; if ($x.Ver) { Remove-Item $x.S }
  }
  if ($mal) { exit 1 }
}
$version = [regex]::Match((Get-Content mod\manifest.sii -Raw -Encoding UTF8), 'package_version:\s*"([^"]+)"').Groups[1].Value
if (-not $version) { throw 'mod\manifest.sii no tiene package_version' }
$Bash = 'C:\Program Files\Git\bin\bash.exe'; $montado = "$Raiz\salida\bajo_aragon"; $scs = "$Raiz\salida\bajo_aragon.scs"
New-Item -ItemType Directory -Force "$Raiz\salida" | Out-Null

Paso 'Compilar'   { & $Dotnet build src\generador -c Release -v q -clp:'ErrorsOnly' }
Paso 'Pruebas'    { & $Dotnet test tests -c Release -v q }
$env:PYTHONIOENCODING = 'utf-8'
Juntos @(
  @{ Nombre = 'Red'; Con = 'python'; Arg = 'scripts\red\red.py'; Salida = 'red.txt' }
  @{ Nombre = 'Vecinos'; Con = $Dotnet; Arg = "`"$Ba11`" volcar `"$Juego`" salida\scs.json sec-0013+0011 sec-0013+0012 sec-0012+0011 sec-0012+0012 sec-0014+0011 sec-0014+0012"; Salida = 'volcar.txt' }
)
Paso 'Vestir'     { python scripts\red\vestido.py > salida\vestir.txt }
Paso 'Rotulos'    { python scripts\red\rotulos.py > salida\rotulos.txt }
Paso 'Relieve'    { python scripts\red\relieve.py > salida\relieve.txt }
Paso 'Silencio'   { python scripts\silencio\montar.py > salida\silencio.log }
Juntos @(
  @{ Nombre = 'Solapes'; Con = 'python'; Arg = 'scripts\red\solapes.py' }
  @{ Nombre = 'Huecos'; Con = 'python'; Arg = 'scripts\red\huecos.py' }
  @{ Nombre = 'Matorral'; Con = 'python'; Arg = 'scripts\red\matorral.py' }
  @{ Nombre = 'Estorbos'; Con = 'python'; Arg = 'scripts\replica\estorbos.py' }
  @{ Nombre = 'Rio'; Con = 'python'; Arg = 'scripts\red\fondo.py' }
  @{ Nombre = 'Velocidad'; Con = 'python'; Arg = 'scripts\red\velocidad.py'; Salida = 'velocidad.txt' }
  @{ Nombre = 'Carteles'; Con = 'python'; Arg = 'scripts\red\carteles.py'; Salida = 'carteles_red.txt' }
)
# La ciudad a tamano real sale de salida\replica: si falta, primero hay que hacerla con scripts/replica/cadena.sh (unos 8 min)
Paso 'Ciudad'     { if (Test-Path salida\replica\modelos.bin) { $global:LASTEXITCODE = 0 } else { & $Bash scripts/replica/cadena.sh } }
# MotorLand sale de salida\circuito: si falta, se hace con scripts/circuito/cadena.sh
Paso 'Circuito'   { if (Test-Path salida\circuito\modelos.bin) { $global:LASTEXITCODE = 0 } else { & $Bash scripts/circuito/cadena.sh } }
Paso 'Zonas'      { python scripts\red\zonas.py > salida\zonas.txt }
Paso 'Generar'    { $env:BA11_DESTINO = 'salida/bajo_aragon'; & $Bash scripts/replica/prueba.sh }
Paso 'Limites'    { & $Dotnet $Ba11 limites $montado salida\relieve.json data\velocidades.json salida\limites.csv }
Paso 'Validar'    { & $Dotnet $Ba11 validar $Juego $montado }

if ($SinInstalar) { Write-Host "Listo: $scs (version $version)"; exit 0 }
Write-Host '== Instalar' -ForegroundColor Cyan
if (Get-Process eurotrucks2 -ErrorAction SilentlyContinue) { Write-Host 'El juego esta abierto: cierralo y repite.' -ForegroundColor Red; exit 1 }
if (-not (Test-Path $Mods)) { throw "no existe la carpeta de mods: $Mods" }
$destino = Join-Path $Mods 'bajo_aragon.scs'
if (Test-Path $destino) {
  if ((Get-FileHash $destino).Hash -eq (Get-FileHash $scs).Hash) { Write-Host 'Ya estaba instalada esta misma version.'; exit 0 }
  $copias = "$Raiz\salida\anteriores"; New-Item -ItemType Directory -Force $copias | Out-Null
  $copia = "$copias\bajo_aragon_$((Get-Item $destino).LastWriteTime.ToString('yyyy-MM-dd_HHmmss')).scs"
  Copy-Item $destino $copia -Force
  if ((Get-FileHash $destino).Hash -ne (Get-FileHash $copia).Hash) { throw 'la copia de seguridad no coincide' }
  Write-Host "Version anterior guardada en $copia" }
Copy-Item $scs $destino -Force
if ((Get-FileHash $destino).Hash -ne (Get-FileHash $scs).Hash) { throw 'el fichero instalado no coincide' }
Write-Host "Instalado: $destino (version $version, $([int]((Get-Date)-$inicio).TotalSeconds) s)" -ForegroundColor Green
