# Entorno del SDK de .NET portatil para bash. Uso: source scripts/net.sh
export DOTNET_ROOT=C:/Users/Ruben/ets2-mcp/dotnet NUGET_PACKAGES=C:/Users/Ruben/ets2-mcp/nuget
export DOTNET_CLI_HOME=C:/Users/Ruben/ets2-mcp/dotnet-home DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
dn(){ /c/Users/Ruben/ets2-mcp/dotnet/dotnet.exe "$@"; }
compilar(){ dn build src/generador -c Release -v q -clp:"ErrorsOnly;Summary" 2>&1 | grep -E "error|Errores" | sort -u | tee /dev/stderr | grep -q "^ *0 Errores"; }   # falla si no compila
ba11(){ dn src/generador/bin/Release/net10.0/ba11.dll "$@"; }
