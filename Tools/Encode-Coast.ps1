param([string]$FFmpeg)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    if (!$FFmpeg) {
        $bin=Get-ChildItem 'Work/MediaTools/imageio_ffmpeg/binaries' -Filter 'ffmpeg*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($bin) {$FFmpeg=$bin.FullName} else {$FFmpeg=(Get-Command ffmpeg.exe -ErrorAction Stop).Source}
    }
    foreach($i in 0..1799){
        if(!(Test-Path -LiteralPath ('Work/CoastFilm/{0:D4}.jpg' -f $i))){throw "Missing frame $i"}
    }
    $art='Natsunagi/Assets/Nagi/Art'
    $filter=@(
        '[1:a]atrim=start=8:duration=60,asetpts=N/SR/TB,volume=0.84[score]',
        '[2:a]aloop=loop=1:size=1632000,atrim=duration=60,volume=1.47[sea]',
        '[3:a]volume=0.54,adelay=6680:all=1[glass]',
        '[4:a]volume=0.35,adelay=27320:all=1[fish]',
        '[score][sea][glass][fish]amix=inputs=4:duration=longest:normalize=0,atrim=duration=60,afade=t=in:st=0:d=0.47,afade=t=out:st=57.51:d=2.49[a]'
    ) -join ';'
    $vf='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,fade=t=in:st=0:d=0.24,fade=t=out:st=59.21:d=0.79'
    & $FFmpeg -loglevel error -y -framerate 30 -i 'Work/CoastFilm/%04d.jpg' -i "$art/SummerLetters.wav" -i "$art/Foam.wav" -i "$art/GlassTap.wav" -i "$art/KoiDrop.wav" -filter_complex $filter -map '0:v:0' -map '[a]' -t 60 -vf $vf -c:v libx264 -crf 16 -preset medium -threads 8 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -metadata 'title=Natsunagi | Clouds and tides' 'Work/AfterRain.mp4'
    if($LASTEXITCODE){throw 'Coast encode failed'}
    $frames=& $FFmpeg -loglevel error -xerror -i 'Work/AfterRain.mp4' -an -progress pipe:1 -f null -
    if($LASTEXITCODE -or !($frames -match '^frame=1800$')){throw 'Expected 1800 decoded frames'}
    $audio=& $FFmpeg -loglevel error -xerror -i 'Work/AfterRain.mp4' -vn -progress pipe:1 -f null -
    $duration=[int64](($audio | Where-Object {$_ -like 'out_time_us=*'} | Select-Object -Last 1) -replace '^out_time_us=','')
    if($LASTEXITCODE -or [Math]::Abs($duration-60000000) -gt 30000){throw 'Audio duration mismatch'}
    Copy-Item -LiteralPath 'Work/AfterRain.mp4' -Destination 'Gallery/AfterRain.mp4' -Force
    $hash=(Get-FileHash -LiteralPath 'Gallery/AfterRain.mp4' -Algorithm SHA256).Hash
    @('Natsunagi / Clouds and tides / ClientSim',
      '20 camera takes in Play mode, continuous shader time. Music and effects mixed separately from project audio.',
      "Decoded frames 1800 / audio $duration us / 1920x1080 / 30 fps",
      "SHA256 $hash") | Set-Content -LiteralPath 'QA/Line/Motion.txt' -Encoding utf8
    Get-Item Gallery/AfterRain.mp4 | Select-Object FullName,Length
} finally {Pop-Location}

