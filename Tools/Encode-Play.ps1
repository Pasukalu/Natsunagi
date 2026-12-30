param([string]$FFmpeg)
$ErrorActionPreference="Stop"
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    if (!$FFmpeg) {
        $bin=Get-ChildItem 'Work/MediaTools/imageio_ffmpeg/binaries' -Filter 'ffmpeg*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($bin) {$FFmpeg=$bin.FullName} else {$FFmpeg=(Get-Command ffmpeg.exe -ErrorAction Stop).Source}
    }
    $logs=Get-Content QA/SeaGlass/Summer.txt,QA/SeaGlass/Feed.txt,QA/SeaGlass/Mail.txt
    foreach($cut in 0..11){
        if($logs -notcontains "Observer shot $cut complete"){throw "Missing ClientSim take $cut"}
    }
    $margins=@($logs | Where-Object {$_ -match '^Framing \d+ minimum projected bounds margin '})
    foreach($cut in 6..9){
        $line=@($margins | Where-Object {$_ -match "^Framing $cut "})
        if($line.Count -ne 1 -or [double]($line[0].Split(' ')[-1].Replace(',','.')) -le 0){throw "Check prop framing on take $cut"}
    }
    foreach ($j in 0..863){
        if (!(Test-Path -LiteralPath ('Work/PlayFilm/{0:D4}.jpg' -f $j))){throw "Missing frame $j"}
    }
    $inputs=@('-hide_banner','-loglevel','error','-y','-framerate','30','-i','Work/PlayFilm/%04d.jpg')
    $tracks=@('SummerLetters 0 0.36','Foam 0 0.82','Furin 0 0.43','Slider 2700 0.43','Paper 5300 0.55','Stamp 6340 0.47','KoiDrop 9900 0.70',
              'Sip 15300 0.33','Uchiwa 17567 0.48','Cotton 20333 0.49','Cotton 22400 0.38','Slider 24300 0.38','Porcelain 26700 0.22')
    $graph='';$bus='';$k=0
    foreach($track in $tracks){
        $name,$delay,$gain=$track.Split(' ');$k++
        $inputs+=@('-i',"Natsunagi/Assets/Nagi/Art/$name.wav")
        $graph+="[$k"+":a]volume=$gain,adelay=$delay"+":all=1[a$k];"
        $bus+="[a$k]"
    }
    $graph+=$bus+"amix=inputs=$k"+":duration=longest:normalize=0,asetpts=N/SR/TB,atrim=duration=28.8,afade=t=in:st=0:d=0.44,afade=t=out:st=27.5:d=1.3[fx]"
    $video='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,fade=t=in:st=0:d=0.28,fade=t=out:st=28.12:d=0.68'
    & $FFmpeg @inputs -filter_complex $graph -map '0:v:0' -map '[fx]' -t 28.8 -vf $video -c:v libx264 -preset medium -crf 16 -threads 8 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -metadata 'title=Natsunagi | Small gestures' 'Work/Play.mp4'
    if($LASTEXITCODE){throw 'Play encode failed'}
    $videoProbe=& $FFmpeg -loglevel error -xerror -i 'Work/Play.mp4' -an -progress pipe:1 -f null -
    if($LASTEXITCODE -or !($videoProbe -match '^frame=864$')){throw 'Expected 864 frames'}
    $audioProbe=& $FFmpeg -loglevel error -xerror -i 'Work/Play.mp4' -vn -progress pipe:1 -f null -
    $duration=[int64](($audioProbe|Where-Object {$_ -like 'out_time_us=*'}|Select-Object -Last 1) -replace '^out_time_us=','')
    if($LASTEXITCODE -or [Math]::Abs($duration-28800000) -gt 30000){throw 'Audio duration mismatch'}
    Copy-Item 'Work/Play.mp4' 'Gallery/Play.mp4' -Force
    $hash=(Get-FileHash 'Gallery/Play.mp4').Hash
    @('Natsunagi | Small gestures | ClientSim', '12 camera takes of desktop input tests. Observer camera, simulator HUD suppressed, separate foley mix.',
      "Decoded frames 864 / audio $duration us / 1920x1080 / 30 fps","SHA256 $hash")+$margins|Set-Content QA/Summer/Play.txt -Encoding utf8
    Get-Item Gallery/Play.mp4|Select-Object FullName,Length
} finally { Pop-Location }
