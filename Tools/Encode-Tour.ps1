param([string]$FFmpeg)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    if (!$FFmpeg) {
        $bin=Get-ChildItem -LiteralPath 'Work\MediaTools\imageio_ffmpeg\binaries' -Filter 'ffmpeg*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($bin) {$FFmpeg=$bin.FullName} else {$FFmpeg=(Get-Command ffmpeg.exe -ErrorAction Stop).Source}
    }
    if (!(Test-Path -LiteralPath 'Work\Frames\3464.jpg')) {throw 'Render the 3465 ClientSim frames with Tools/Unity.ps1 -Stage Tour first.'}
    $sound='Natsunagi\Assets\Nagi\Art'
    $filter=@(
        '[1:a]aloop=loop=4:size=1632000,atrim=duration=115.5,asetpts=N/SR/TB,volume=1.04[shore]',
        '[2:a]aloop=loop=4:size=1392000,atrim=duration=115.5,asetpts=N/SR/TB,volume=0.58,pan=stereo|c0=0.9*c0|c1=0.74*c0[bell]',
        '[3:a]volume=0.22,asplit=2[b1][b2]',
        '[b1]adelay=63567:all=1[sunset]',
        '[b2]adelay=73700:all=1[night]',
        '[4:a]volume=0.44,asplit=2[p1][p2]',
        '[p1]adelay=18533:all=1[journal]',
        '[p2]adelay=29433:all=1[turn]',
        '[5:a]volume=0.56,adelay=21600:all=1[purr]',
        '[6:a]volume=0.50,asplit=2[s1][s2]',
        '[s1]adelay=26333:all=1[press]',
        '[s2]adelay=29433:all=1[stamp]',
        '[7:a]volume=0.61,adelay=35833:all=1[chime]',
        '[8:a]volume=0.58,adelay=82000:all=1[fireworks]',
        '[9:a]volume=0.57,adelay=52767:all=1[koi]',
        '[10:a]volume=0.22,adelay=113167:all=1[dimmer]',
        '[11:a]volume=0.63[music]',
        '[music][koi][dimmer][fireworks][shore][bell][sunset][night][journal][turn][purr][press][stamp][chime]amix=inputs=14:duration=longest:normalize=0,asetpts=N/SR/TB,atrim=duration=115.5,afade=t=in:st=0:d=0.6,afade=t=out:st=113.3:d=2.2[a]'
    ) -join ';'
    $video='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,fade=t=in:st=0:d=0.45,fade=t=out:st=114.3:d=1.2'
    & $FFmpeg -hide_banner -loglevel error -y -framerate 30 -i 'Work\Frames\%04d.jpg' -i "$sound\Foam.wav" -i "$sound\Furin.wav" -i "$sound\Porcelain.wav" -i "$sound\Paper.wav" -i "$sound\Purr.wav" -i "$sound\Stamp.wav" -i "$sound\GlassTap.wav" -i "$sound\Hanabi.wav" -i "$sound\KoiDrop.wav" -i "$sound\Porcelain.wav" -i "$sound\SummerLetters.wav" -filter_complex $filter -map '0:v:0' -map '[a]' -t 115.5 -vf $video -c:v libx264 -crf 17 -preset medium -threads 8 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -ar 48000 -b:a 192k -movflags +faststart -metadata 'title=Natsunagi | After the rain' 'Work\Tour.mp4'
    if($LASTEXITCODE){throw "Encoding error $LASTEXITCODE"}
    $videoProgress=& $FFmpeg -loglevel error -xerror -i 'Work\Tour.mp4' -an -progress pipe:1 -f null -
    if($LASTEXITCODE){throw "Decode error $LASTEXITCODE"}
    $count=[int](($videoProgress | Where-Object {$_ -like 'frame=*'} | Select-Object -Last 1) -replace '^frame=','')
    if($count -ne 3465){throw "Expected 3465 frames, decoded $count."}
    $progress=& $FFmpeg -loglevel error -xerror -i 'Work\Tour.mp4' -vn -progress pipe:1 -f null -
    if($LASTEXITCODE){throw "Audio decode error $LASTEXITCODE"}
    $duration=[int64](($progress | Where-Object {$_ -like 'out_time_us=*'} | Select-Object -Last 1) -replace '^out_time_us=','')
    if([Math]::Abs($duration-115500000) -gt 30000){throw "Audio duration $duration us, expected 115.5 s."}
    Copy-Item -LiteralPath 'Work\Tour.mp4' -Destination 'Gallery\Natsunagi.mp4' -Force
    $hash=(Get-FileHash -LiteralPath 'Gallery\Natsunagi.mp4' -Algorithm SHA256).Hash
    @('NATSUNAGI / After the rain / ClientSim',
      '29 scripted shots, 1920 x 1080, 30 fps. Audio mixed separately from ten project assets including Summer Letters.',
      "Decoded video frames $count / audio duration $duration microseconds",
      "SHA256 $hash") | Set-Content -LiteralPath 'QA\Tour.txt' -Encoding utf8
    Get-Item -LiteralPath 'Gallery\Natsunagi.mp4' | Select-Object FullName,Length
} finally {Pop-Location}
