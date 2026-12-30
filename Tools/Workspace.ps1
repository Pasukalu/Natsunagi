function Mount-NatsunagiWorkspace([string]$Root) {
    # Unity 2022 Mono and ClientSim may fail on a Unicode assembly path.
    # Use a free, temporary drive letter. Never modify an existing mapping.
    if ($Root -notmatch '[^\x00-\x7F]') { return $null }
    foreach ($letter in 'N:','J:','Q:','V:','W:','X:','Y:','Z:') {
        if ([Environment]::GetLogicalDrives() -contains ($letter+'\')) {continue}
        & "$env:SystemRoot\System32\subst.exe" $letter $Root | Out-Null
        if ($LASTEXITCODE -eq 0) {return $letter}
    }
    throw 'No free drive letter. Extract the project to a path with ASCII characters only.'
}
function Dismount-NatsunagiWorkspace([string]$Letter,[string]$Root) {
    if(!$Letter){return}
    $tool="$env:SystemRoot\System32\subst.exe"
    if (-not ('NagiDrives' -as [type])) {
        Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class NagiDrives {
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode)]
    public static extern uint QueryDosDevice(string name, System.Text.StringBuilder path, int size);
}
'@
    }
    $buf=[System.Text.StringBuilder]::new(32768)
    $n=[NagiDrives]::QueryDosDevice($Letter,$buf,$buf.Capacity)
    if($n -gt 0 -and $buf.ToString() -eq ('\??\'+$Root)){& $tool $Letter /D | Out-Null}
}
