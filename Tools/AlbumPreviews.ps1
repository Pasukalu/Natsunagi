# Lightweight previews for offline browsing. Keep original Unity captures intact.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=(Get-Item -LiteralPath "$PSScriptRoot/..").FullName
$dir=Join-Path $root 'Gallery/Preview'
$encoder=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$settings=[Drawing.Imaging.EncoderParameters]::new(1)
$settings.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]90)
$small=[Drawing.Bitmap]::new(896,504)
$graphics=[Drawing.Graphics]::FromImage($small)
$graphics.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$graphics.PixelOffsetMode=[Drawing.Drawing2D.PixelOffsetMode]::HighQuality
try {
    foreach($source in 'Gallery','Gallery/Line','Gallery/West','QA/InPlay','QA/SeaGlass/Play','QA/OnFoot','QA/Summer/Close','QA/Summer/Play'){
        foreach($file in Get-ChildItem -LiteralPath (Join-Path $root $source) -Filter '*.jpg' -File){
            if($file.Name -eq 'LastTarget.jpg'){continue}
            $out=Join-Path $dir $file.Name
            $original=[Drawing.Image]::FromFile($file.FullName)
            try {
                if($original.Width*9 -ne $original.Height*16){throw $file.Name}
                $graphics.DrawImage($original,0,0,896,504)
                $small.Save($out,$encoder,$settings)
            } finally {$original.Dispose()}
        }
    }
} finally {$graphics.Dispose();$small.Dispose();$settings.Dispose()}
