param([string]$Stage="Prepare", [string]$Target="Win64", [string]$Log="", [string]$Editor="", [switch]$Stay)
$ErrorActionPreference='Stop'
$orig=(Get-Item -LiteralPath "$PSScriptRoot\..").FullName
. (Join-Path $PSScriptRoot 'Workspace.ps1')
$letter=Mount-NatsunagiWorkspace $orig
$root=if($letter){$letter}else{$orig}
try {
$lock=Join-Path $root 'Natsunagi\Temp\UnityLockfile'
if(Test-Path -LiteralPath $lock){
    # Failed command-line compiles can leave an empty marker after exit.
    # A live editor must keep its own lock. Unity also enforces it on open.
    if(Get-Process -Name Unity -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*\Editor\Unity.exe" }){throw 'Close the Unity project before running a batch check.'}
    try{$stream=[IO.File]::Open($lock,'Open','ReadWrite','None'); $stream.Dispose()}
    catch{throw 'The project lock is in use. Close the Unity project before running a batch check.'}
    if((Get-Item -LiteralPath $lock).Length -eq 0){
        Rename-Item -LiteralPath $lock -NewName ('Previous-UnityLock-'+[guid]::NewGuid().ToString('N'))
    }
}
if (!(Test-Path -LiteralPath "$root\QA")) {New-Item -ItemType Directory -Path "$root\QA" | Out-Null}
if (!$Editor) {
    $Editor=@($env:NATSUNAGI_EDITOR,"$root\Work\Unity22\Editor\Unity.exe",
        "$env:ProgramFiles\Unity\Hub\Editor\2022.3.22f1\Editor\Unity.exe",
        "$env:ProgramFiles\Unity\Hub\Editor\2022.3.22f1c1\Editor\Unity.exe") |
        Where-Object {$_ -and (Test-Path -LiteralPath $_ -PathType Leaf)} | Select-Object -First 1
}
if (!$Editor){throw 'Use -Editor with the full path to Unity.exe (2022.3.22f1).'}
if (!$Log) {$Log=$Stage+"-"+$Target}
$argsList=@('-batchmode','-force-d3d11','-projectPath',"`"$root\Natsunagi`"",'-logFile',"`"$root\QA\$Log.log`"",'-buildTarget',$Target,'-executeMethod',"Nagi$Stage.Run")
if (!$Stay -and $Stage -notin 'Build','CinemaProof','MinamiWade','CraftProof','FloatFit','Tasting','Listen','MaruRun','LightTest','Simulation','BookTest','Walk','Tour','MirrorCheck','Stroll','Hands','Counter','PierTest','Machine','RemoteTest','Summer','Feed','Mail','Encore','Wade','PierWade','SouthWade','Tracks','Lookout','LineFilm','LiveShow','WindFilm') {$argsList+='-quit'}
$process=Start-Process -FilePath $Editor -WindowStyle Hidden -WorkingDirectory "$root\Natsunagi" -ArgumentList $argsList -PassThru
$process.WaitForExit()
Get-Content -LiteralPath "$root\QA\$Log.log" | Select-String 'NAGI |error CS|Unhandled|failed to execute|Aborting batchmode|: error |: Error:|Exception:|Compilation failed|Shader error' | Select-Object -Last 30 | ForEach-Object { $_.Line }
} finally { Dismount-NatsunagiWorkspace $letter $orig }
exit $process.ExitCode


