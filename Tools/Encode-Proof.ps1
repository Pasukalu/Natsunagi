param([string]$Before,[string]$FFmpeg,[switch]$ShowOnly)
$ErrorActionPreference='Stop'
Push-Location (Join-Path $PSScriptRoot '..')
try {
 if(!$FFmpeg){
  $bin=Get-ChildItem Work/MediaTools/imageio_ffmpeg/binaries -Filter 'ffmpeg*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
  if($bin){$FFmpeg=$bin.FullName}else{$FFmpeg=(Get-Command ffmpeg.exe).Source}
 }
 $options=@('-c:v','libx264','-threads','8','-crf','15','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart')
 function Confirm-Media([string]$title,[int]$frames){
    if($LASTEXITCODE){throw "Encoding failed $title"}
    $file="Work/$title.mp4"
    $report=& $FFmpeg -loglevel error -xerror -i $file -progress pipe:1 -f null -
    if($LASTEXITCODE -or !($report -match "^frame=$frames$")){throw "$title frame count"}
    Copy-Item $file "Gallery/$title.mp4" -Force
    "$title / $frames decoded frames / SHA256 "+(Get-FileHash "Gallery/$title.mp4").Hash
 }
 $convert='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
 $mix=Get-Content Work/LiveShow/Mix.txt
 $rate=[int]$mix[-1]
 $showSeconds=[int](Get-Content Natsunagi/Assets/Nagi/Editor/Plan.json -Encoding UTF8 -Raw | ConvertFrom-Json).festival.width+1
 if($rate -le 0 -or [math]::Abs((Get-Item Work/LiveShow/Mix.f32).Length/8-$rate*$showSeconds) -gt 2048){throw 'Mix duration'}
 & $FFmpeg -loglevel error -y -framerate 30 -i 'Work/LiveShow/%04d.jpg' -f f32le -ar $rate -ac 2 -i 'Work/LiveShow/Mix.f32' -map 0:v -map 1:a -t $showSeconds -vf $convert @options -c:a aac -b:a 256k -metadata 'title=Natsunagi | 海上花火' Work/Hanabi.mp4
 $mix+=Confirm-Media Hanabi ($showSeconds*30)
 $mix | Set-Content QA/Line/LiveShow.txt
 if($ShowOnly){return}
 if(!$Before){throw 'Supply -Before with the folder of matching pre-change frames.'}
 $beforeCSV=Join-Path $Before 'timeline.csv'
 if(!(Test-Path -LiteralPath $beforeCSV) -or !(Test-Path -LiteralPath Work/Compare/timeline.csv)){throw 'Run the current Compare capture on both versions before encoding.'}
 if((Get-FileHash -LiteralPath $beforeCSV).Hash -ne (Get-FileHash Work/Compare/timeline.csv).Hash){throw 'Before and after camera positions or time steps differ'}
 foreach($dir in $Before,"Work/Compare"){foreach($i in 0..1079){if(!(Test-Path -LiteralPath ("$dir/{0:D4}.jpg" -f $i))){throw "Missing frame $dir $i"}}}
 $text="drawtext=fontfile='C\:/Windows/Fonts/msyh.ttc':fontsize=32:fontcolor=0xFCFAEE"
 $filter=@('[0:v][1:v]hstack=inputs=2:shortest=1', $convert, 'pad=1920:1080:0:108:0x122433',
    "$text`:text='修改前':x=442:y=36",
    "$text`:text='修改后':x=1402:y=36:fontcolor=0x94E2D4",
    'drawbox=x=959:y=108:w=2:h=864:color=0x122433:t=fill',
    "$text`:text='01    终点信号牌   /   横移视线':x=(w-tw)/2:y=1004:enable='lt(t,4)'",
    "$text`:text='02    云层   /   固定镜头 · 16 倍速':x=(w-tw)/2:y=1004:enable='gte(t,4)*lt(t,10)'",
    "$text`:text='03    栈桥倒影   /   实时':x=(w-tw)/2:y=1004:enable='gte(t,10)*lt(t,14)'",
    "$text`:text='04    帆船倒影   /   实时':x=(w-tw)/2:y=1004:enable='gte(t,14)'") -join ','
 & $FFmpeg -loglevel error -y -framerate 60 -i "$Before/%04d.jpg" -framerate 60 -i 'Work/Compare/%04d.jpg' -filter_complex $filter -t 18 -an @options -metadata 'title=Natsunagi | 同机位对照' Work/Compare.mp4
 Confirm-Media Compare 1080 | Set-Content QA/Line/Compare.txt
 Copy-Item Work/Compare/timeline.csv QA/Line/Timeline.csv -Force
} finally {Pop-Location}
