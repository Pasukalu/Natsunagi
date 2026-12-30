param([string]$FFmpeg)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    if (!$FFmpeg) {
        $bin=Get-ChildItem 'Work/MediaTools/imageio_ffmpeg/binaries' -Filter 'ffmpeg*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($bin) {$FFmpeg=$bin.FullName} else {$FFmpeg=(Get-Command ffmpeg.exe -ErrorAction Stop).Source}
    }
    $art='Natsunagi/Assets/Nagi/Art'
    $mix=New-Item -ItemType Directory -Force -Path 'Gallery/Audio'
    $results=@('Natsunagi / offline listening copies of project audio, 48 kHz. No game mix or microphone audio.',
        'Steps use each of the six source clips once, alternating left and right takes with changing stride.')
    foreach ($clip in 'SummerLetters','GlassTap','Wade') {
        $inputList=@()
        $graph=''
        if($clip -eq 'Wade'){
            $delays=@(160,1030,1800,2490,3120,3710)
            $i=0
            foreach ($take in 'Wade','Wade4','Wade2','Wade6','Wade3','Wade5') {
                $inputList+=@('-i',"$art/$take.wav")
                $graph+="[$i"+':a]adelay='+$delays[$i]+":all=1[s$i];"
                $i++
            }
            $graph+='[s0][s1][s2][s3][s4][s5]amix=inputs=6:duration=longest:normalize=0,apad=whole_dur=5,atrim=duration=5[out]'
            $length=5.0
        }else{
            $inputList+=@('-i',"$art/$clip.wav")
            $graph='[0:a]anull[out]'
            $length=if($clip -eq 'SummerLetters'){115.5}else{2.6}
        }
        $out=Join-Path $mix.FullName ($clip+'.mp3')
        & $FFmpeg -hide_banner -loglevel error -y @inputList -filter_complex $graph -map '[out]' -map_metadata -1 -ar 48000 -c:a libmp3lame -b:a 192k -metadata "title=Natsunagi | $clip" $out
        if($LASTEXITCODE){throw "Could not encode $clip"}
        $progress=& $FFmpeg -loglevel error -xerror -i $out -vn -progress pipe:1 -f null -
        if($LASTEXITCODE){throw "Could not decode $clip"}
        $n=[int64](($progress | Where-Object {$_ -like 'out_time_us=*'} | Select-Object -Last 1) -replace '^out_time_us=','')
        if([Math]::Abs($n-$length*1000000) -gt 30000){throw "Duration mismatch for $clip"}
        $hash=(Get-FileHash -LiteralPath $out -Algorithm SHA256).Hash
        $results+="PASS   $clip / $n us / $hash"
    }
    $results+='Failed checks: 0'
    $results | Set-Content 'QA/Line/Listening.txt' -Encoding utf8
    $results
} finally {Pop-Location}
