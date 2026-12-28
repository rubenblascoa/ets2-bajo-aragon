# Rutas de este PC. Se pueden cambiar con variables de entorno, sin tocar este fichero.
$ErrorActionPreference = 'Stop'
$Raiz   = Split-Path $PSScriptRoot
$Juego  = if ($env:BA11_JUEGO)  { $env:BA11_JUEGO }  else { 'C:\Program Files (x86)\Steam\steamapps\common\Euro Truck Simulator 2' }
$Mods   = if ($env:BA11_MODS)   { $env:BA11_MODS }   else { Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Euro Truck Simulator 2\mod' }
$Prueba = if ($env:BA11_PRUEBA) { $env:BA11_PRUEBA } else { 'C:\Users\Ruben\ets2-mcp\data\ba11juego' }   # carpeta aislada del juego
$portatil = 'C:\Users\Ruben\ets2-mcp'
$Dotnet = 'dotnet'
if (Test-Path "$portatil\dotnet\dotnet.exe") {      # SDK de .NET portatil: no esta instalado en Windows
  $Dotnet = "$portatil\dotnet\dotnet.exe"; $env:DOTNET_ROOT = "$portatil\dotnet"
  $env:NUGET_PACKAGES = "$portatil\nuget"; $env:DOTNET_CLI_HOME = "$portatil\dotnet-home" }
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'; $env:DOTNET_NOLOGO = '1'
$Ba11 = "$Raiz\src\generador\bin\Release\net10.0\ba11.dll"
