# Regenerate both 4K font atlases using Windows typefaces (no fonts shipped).
$ErrorActionPreference='Stop'
$root = (Get-Item -LiteralPath "$PSScriptRoot\..").FullName
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$work = Join-Path $root 'Work'
if(!(Test-Path -LiteralPath $work)){ New-Item -Path $work -ItemType Directory | Out-Null }
& $compiler /nologo /target:exe /codepage:65001 /optimize+ "/out:$work\Letterpress.exe" "$PSScriptRoot\Letterpress.cs" "$PSScriptRoot\Library.cs" "$PSScriptRoot\Minato.cs" "$PSScriptRoot\Passport.cs" "$PSScriptRoot\SeaGlass.cs"
if($LASTEXITCODE){throw 'Letterpress compilation failed'}
Push-Location -LiteralPath $root
try {
    & "$work\Letterpress.exe"
    if($LASTEXITCODE){throw 'Letterpress rendering failed'}
} finally {Pop-Location}
