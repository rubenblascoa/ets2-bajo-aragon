# Entorno del SDK de .NET portatil. Uso: source herramientas/net.sh
export DOTNET_ROOT=C:/Users/Ruben/ets2-mcp/dotnet NUGET_PACKAGES=C:/Users/Ruben/ets2-mcp/nuget
export DOTNET_CLI_HOME=C:/Users/Ruben/ets2-mcp/dotnet-home DOTNET_CLI_TELEMETRY_OPTOUT=1
dn(){ /c/Users/Ruben/ets2-mcp/dotnet/dotnet.exe "$@"; }
compilar(){ dn build herramientas/mapa -c Release -nologo -v q -clp:"ErrorsOnly;Summary" -p:WarningLevel=0 2>&1 | grep -E "error|Errores" | sort -u; }
mapa(){ dn herramientas/mapa/bin/Release/net10.0/mapa.dll "$@"; }
