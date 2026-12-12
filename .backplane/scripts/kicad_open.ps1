# Does KiCad have this project open?  Every visible top-level window of the KiCad processes is listed
# (the project manager and each editor are separate windows of one process; Process.MainWindowTitle shows
# only one of them), then the lock files of the project.  Exit code 0: closed, 1: open.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File kicad_open.ps1 [-Project wifi-uart] [-Dir <project folder>]
param(
    [string]$Project = 'wifi-uart',
    [string]$Dir = ''
)
$ErrorActionPreference = 'Stop'
if (-not $Dir) { $Dir = [System.IO.Path]::GetFullPath((Join-Path (Split-Path -Parent $PSScriptRoot) '..\boards\wifi-uart')) }

Add-Type -TypeDefinition @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public static class KicadWindows {
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr lParam);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder sb, int max);
    [DllImport("user32.dll")] public static extern int GetWindowTextLength(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
    public static List<string> Titles(HashSet<uint> pids) {
        List<string> found = new List<string>();
        EnumWindows(delegate(IntPtr h, IntPtr l) {
            if (!IsWindowVisible(h)) return true;
            uint pid; GetWindowThreadProcessId(h, out pid);
            if (!pids.Contains(pid)) return true;
            int n = GetWindowTextLength(h);
            if (n == 0) return true;
            StringBuilder sb = new StringBuilder(n + 1);
            GetWindowText(h, sb, sb.Capacity);
            if (sb.ToString().Trim().Length > 0) found.Add(sb.ToString());
            return true;
        }, IntPtr.Zero);
        return found;
    }
}
"@

$pids = New-Object 'System.Collections.Generic.HashSet[uint32]'
$procs = @(Get-Process | Where-Object { $_.ProcessName -match '^(kicad|eeschema|pcbnew|kicad-cli)$' })
foreach ($p in $procs) {
    if ($p.ProcessName -eq 'kicad-cli') { [void]$pids.Add([uint32]$p.Id) }   # a headless server has no window; listed for information
    else { [void]$pids.Add([uint32]$p.Id) }
}
$titles = [KicadWindows]::Titles($pids)
$open = $false
foreach ($t in $titles) {
    $hit = ($t -like "*$Project*")
    if ($hit) { $open = $true }
    Write-Output ('window: ' + $t)
}
foreach ($ext in 'kicad_pro', 'kicad_pcb', 'kicad_sch') {
    $lock = Join-Path $Dir ('~{0}.{1}.lck' -f $Project, $ext)
    if (Test-Path -LiteralPath $lock) { Write-Output ('lock: ' + (Split-Path -Leaf $lock)) }
}
foreach ($p in $procs) {
    if ($p.ProcessName -match '^kicad') { Write-Output ('process: {0} pid {1} started {2}' -f $p.ProcessName, $p.Id, $p.StartTime.ToString('yyyy-MM-dd HH:mm:ss')) }
}
if ($open) { Write-Output 'OPEN' } else { Write-Output 'CLOSED' }
if ($open) { exit 1 }
exit 0
