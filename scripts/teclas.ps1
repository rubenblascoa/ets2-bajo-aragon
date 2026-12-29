# Pulsa teclas SOLO si la ventana activa es la del proceso indicado. Formato: E:200 W:15000 (tecla:ms); -:3000 espera
param([int]$Id,[string]$Teclas,[string]$Prefijo)
Add-Type 'using System; using System.Runtime.InteropServices; public class K { [DllImport("user32.dll")] public static extern void keybd_event(byte v, byte s, uint f, UIntPtr e); [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint c, uint t); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y); [StructLayout(LayoutKind.Sequential)] public struct KI { public ushort v; public ushort s; public uint f; public uint t; public UIntPtr e; } [StructLayout(LayoutKind.Explicit,Size=40)] public struct IN { [FieldOffset(0)] public uint tipo; [FieldOffset(8)] public KI k; } [DllImport("user32.dll")] public static extern uint SendInput(uint n, IN[] i, int c); public static void Letra(char c){ foreach (uint f in new uint[]{4,6}) { IN[] a=new IN[1]; a[0].tipo=1; a[0].k.s=c; a[0].k.f=f; SendInput(1,a,40); System.Threading.Thread.Sleep(15); } } public static uint Act(){ uint p; GetWindowThreadProcessId(GetForegroundWindow(), out p); return p; } }'
$Codigos=@{E=0x45;W=0x57;S=0x53;A=0x41;D=0x44;SPACE=0x20;ENTER=0x0D;ESC=0x1B;CONSOLA=0xDC;M=0x4D;N1=0x31;N2=0x32;N3=0x33;N4=0x34;N5=0x35;N0=0x30;F5=0x74;MAS=0xA0}
if([K]::Act() -ne $Id){ [K]::SetForegroundWindow((Get-Process -Id $Id).MainWindowHandle)|Out-Null; Start-Sleep 1 }
[K]::SetCursorPos(960,540)|Out-Null   # el raton mueve el volante: centrado
$n=0
foreach($t in $Teclas -split ' '){ $k,$ms=$t -split ':'
  if([K]::Act() -ne $Id){ "la ventana activa no es el juego: paro"; exit 1 }
  if($t.StartsWith('T=')){ foreach($c in $t.Substring(2).Replace('_',' ').ToCharArray()){ [K]::Letra($c) }; continue }     # T=texto_con_espacios
  if($k -eq '-'){ Start-Sleep -Milliseconds $ms; continue }
  if($k -eq 'FOTO'){ $n++; & "$PSScriptRoot\captura.ps1" -Id $Id -Salida "$Prefijo$n.png" | Out-Null; "$(Get-Date -Format HH:mm:ss.fff) foto $n"; continue }
  $v=[byte]$Codigos[$k]; $s=[byte][K]::MapVirtualKey($v,0); [K]::keybd_event($v,$s,0,[UIntPtr]::Zero)
  $f=(Get-Date).AddMilliseconds($ms); while((Get-Date) -lt $f -and [K]::Act() -eq $Id){ Start-Sleep -Milliseconds 50 }
  [K]::keybd_event($v,$s,2,[UIntPtr]::Zero) }
