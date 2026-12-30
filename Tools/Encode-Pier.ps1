param([string]$FFmpeg)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    if (!$FFmpeg) {
        $bin=Get-ChildItem 'Work/MediaTools/imageio_ffmpeg/binaries' -Filter 'ffmpeg*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($bin) {$FFmpeg=$bin.FullName} else {$FFmpeg=(Get-Command ffmpeg.exe).Source}
    }
    $report=Get-Content QA/SeaGlass/PierWade.txt
    if($report[-1] -notmatch 'Failed checks: 0$'){throw 'PierWade must pass first'}
    $stamps=Import-Csv QA/SeaGlass/PierWade.csv
    if($stamps.Count -ne 480){throw 'PierWade requires 480 distinct samples'}
    foreach($i in 0..479){
        $row=$stamps[$i]
        if([int]$row.frame -ne $i -or ([int]$row.unityFrame-[int]$stamps[0].unityFrame) -ne $i -or [math]::Abs([double]$row.seconds-$i/60.0) -gt .001){throw "Dropped frame $i"}
        if(!(Test-Path -LiteralPath ('Work/PierWade/{0:D4}.jpg' -f $i))){throw "Missing frame $i"}
    }
    $vf='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
    & $FFmpeg -loglevel error -y -framerate 60 -i 'Work/PierWade/%04d.jpg' -vf $vf -frames:v 480 -an -c:v libx264 -crf 13 -preset fast -threads 8 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -metadata 'title=Natsunagi | 栈桥浅滩 · 连续横移' 'Work/PierWalk.mp4'
    if($LASTEXITCODE){throw 'PierWalk encode failed'}
    $probe=& $FFmpeg -loglevel error -xerror -i 'Work/PierWalk.mp4' -an -progress pipe:1 -f null -
    if($LASTEXITCODE -or !($probe -match '^frame=480$')){throw 'PierWalk decode failed'}
    Copy-Item -LiteralPath 'Work/PierWalk.mp4' -Destination 'Gallery/PierWalk.mp4' -Force
    $hash=(Get-FileHash -LiteralPath 'Gallery/PierWalk.mp4').Hash
    @('Natsunagi / Pier walk / 480 decoded frames / 1920x1080 / 60 Hz / no audio',
      'One uninterrupted ClientSim take, virtual A/D and a camera looking from the tracked head towards the stairs.',
      "SHA256 $hash") | Set-Content -LiteralPath 'QA/Line/PierWalk.txt' -Encoding utf8
    Get-Content QA/Line/PierWalk.txt
} finally {Pop-Location}
