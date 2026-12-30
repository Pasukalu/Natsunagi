# Typeset the Unity capture inside the central 16:9 region of the 4:3 upload.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=(Get-Item "$PSScriptRoot/..").FullName
$photo=[Drawing.Image]::FromFile("$root/QA/Cover/Pier.jpg")
$card=[Drawing.Bitmap]::new(2560,1920)
$g=[Drawing.Graphics]::FromImage($card)
$g.DrawImageUnscaled($photo,0,0)
$photo.Dispose()
$g.SmoothingMode='AntiAlias'
function Write-CoverTitle([string]$label,[string]$family,[float]$size,[float]$top,[float]$left,[float]$tracking,[float]$border){
    $font=[Drawing.FontFamily]::new($family)
    $path=[Drawing.Drawing2D.GraphicsPath]::new()
    foreach($letter in $label.ToCharArray()){
        $path.AddString([string]$letter,$font,0,$size,[Drawing.PointF]::new($left,$top),[Drawing.StringFormat]::GenericTypographic)
        $left+=$tracking
    }
    $bounds=$path.GetBounds()
    $move=[Drawing.Drawing2D.Matrix]::new()
    $move.Translate(655-$bounds.Left-$bounds.Width/2,$top-$bounds.Top)
    $path.Transform($move)
    foreach($w in 5,3,1.7,1){
        $alpha=if($w -eq 1){210}else{32}
        $pen=[Drawing.Pen]::new([Drawing.Color]::FromArgb($alpha,24,19,34),[float]($border*$w))
        $pen.LineJoin='Round'
        $g.DrawPath($pen,$path)
        $pen.Dispose()
    }
    $g.FillPath([Drawing.Brushes]::FloralWhite,$path)
    $path.Dispose();$move.Dispose();$font.Dispose()
}
Write-CoverTitle '夏凪郵便局' 'Yu Mincho Demibold' 217 1258 0 222 13
Write-CoverTitle 'NATSUNAGI POST OFFICE' 'Georgia' 48 1501 0 46 8
$g.Dispose()
function Export-CoverFile($filename,$width,$height,$y,$srcHeight){
    $dest=[Drawing.Bitmap]::new($width,$height)
    $ctx=[Drawing.Graphics]::FromImage($dest)
    $ctx.InterpolationMode='HighQualityBicubic'
    $ctx.PixelOffsetMode='HighQuality'
    $attr=[Drawing.Imaging.ImageAttributes]::new()
    $attr.SetWrapMode('TileFlipXY')
    $ctx.DrawImage($card,[Drawing.Rectangle]::new(0,0,$width,$height),0,$y,2560,$srcHeight,[Drawing.GraphicsUnit]::Pixel,$attr)
    $dest.Save("$root/$filename",[Drawing.Imaging.ImageFormat]::Png)
    $ctx.Dispose();$dest.Dispose();$attr.Dispose()
}
Export-CoverFile 'Gallery/Natsunagi-Cover.png' 1920 1080 240 1440
Export-CoverFile 'Gallery/Natsunagi-VRC-1200x900.png' 1200 900 0 1920
Export-CoverFile 'QA/Cover/RoomCard.png' 636 358 240 1440
$card.Dispose()
