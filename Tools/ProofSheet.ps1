param([string]$Source="QA/Views",[string]$Destination="QA/AfterRain/Review.jpg",
      [string]$Ids="",[int]$Columns=3,[int]$Width=480)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$frames=@(Get-ChildItem -LiteralPath $Source -File -Filter '*.jpg' | Sort-Object Name)
if ($Ids) { $frames=@(foreach ($n in $Ids.Split(',')) { $frames | Where-Object {$_.Name.StartsWith(('{0:D2} ' -f [int]$n))} }) }
if (!$frames.Count) { throw 'No review frames' }
$h=[int]($Width*9/16)
$sheet=[Drawing.Bitmap]::new($Columns*$Width,([int][Math]::Ceiling($frames.Count/$Columns))*($h+24))
$g=[Drawing.Graphics]::FromImage($sheet)
$g.Clear([Drawing.Color]::FromArgb(25,30,35))
$g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$font=[Drawing.Font]::new('Segoe UI',11)
for ($k=0;$k -lt $frames.Count;$k++) {
    $x=($k%$Columns)*$Width
    $y=([int][Math]::Floor($k/$Columns))*($h+24)
    $im=[Drawing.Image]::FromFile($frames[$k].FullName)
    $g.DrawImage($im,$x,$y,$Width,$h)
    $im.Dispose()
    $g.DrawString($frames[$k].BaseName,$font,[Drawing.Brushes]::White,[single]($x+7),[single]($y+$h+2))
}
$sheet.Save([IO.Path]::GetFullPath($Destination),[Drawing.Imaging.ImageFormat]::Jpeg)
$font.Dispose()
$g.Dispose()
$sheet.Dispose()
