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
$version = [regex]::Match((Get-Content mod\manifest.sii -Raw -Encoding UTF8), 'package_version:\s*"([^"]+)"').Groups[1].Value
if (-not $version) { throw 'mod\manifest.sii no tiene package_version' }
$montado = "$Raiz\salida\bajo_aragon"; $scs = "$Raiz\salida\bajo_aragon.scs"
New-Item -ItemType Directory -Force "$Raiz\salida" | Out-Null

Paso 'Compilar'   { & $Dotnet build src\generador -c Release -v q -clp:'ErrorsOnly' }
Paso 'Pruebas'    { & $Dotnet test tests -c Release -v q }
$env:PYTHONIOENCODING = 'utf-8'
Paso 'Red'        { python scripts\red\red.py > salida\red.txt }
Paso 'Vecinos'    { & $Dotnet $Ba11 volcar $Juego salida\scs.json sec-0013+0011 sec-0013+0012 sec-0012+0011 sec-0012+0012 > salida\volcar.txt }
Paso 'Vestir'     { python scripts\tramo\vestir.py > salida\vestir.txt; if (-not $LASTEXITCODE) { python scripts\tramo\casco.py > salida\casco.txt } }
Paso 'Rotulos'    { python scripts\red\rotulos.py > salida\rotulos.txt }
Paso 'Relieve'    { python scripts\red\relieve.py > salida\relieve.txt }
Paso 'Solapes'    { python scripts\red\solapes.py }
Paso 'Matorral'   { python scripts\red\matorral.py }
Paso 'Rio'        { python scripts\red\fondo.py }
Paso 'Velocidad'  { python scripts\red\velocidad.py > salida\velocidad.txt }
Paso 'Carteles'   { python scripts\red\carteles.py > salida\carteles_red.txt }
Paso 'Generar'    { & $Dotnet $Ba11 generar $Juego data\ruta_escala.json salida\relieve.json salida\relieve.bin data\velocidades.json mod $montado }
Paso 'Limites'    { & $Dotnet $Ba11 limites $montado salida\relieve.json data\velocidades.json salida\limites.csv }
Paso 'Validar'    { & $Dotnet $Ba11 validar $Juego $montado }
Paso 'Empaquetar' { & $Dotnet $Ba11 empaquetar $montado $scs }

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
