param(
    [string]$ZdsrDir = 'C:\Program Files (x86)\zdsr\zdsr',
    [string]$Configuration = 'Release'
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$project = Join-Path $root 'addin\LocalTranslationAddin\LocalTranslationAddin.csproj'
$out = Join-Path $env:LOCALAPPDATA 'zdsr-local-translate-build'

if (-not (Get-Command dotnet -ErrorAction SilentlyContinue)) {
    throw 'dotnet was not found. Install the .NET SDK (or Visual Studio with .NET desktop workload) first.'
}
if (-not (Test-Path (Join-Path $ZdsrDir 'ZDSRTranslationAddin.dll'))) {
    throw "ZDSRTranslationAddin.dll was not found in $ZdsrDir. Pass -ZdsrDir with your ZDSR installation directory."
}

New-Item -ItemType Directory -Force $out | Out-Null
dotnet build $project -c $Configuration -o $out `
    -p:ZdsrDir="$ZdsrDir" -p:BaseIntermediateOutputPath="$out\obj\"

Write-Host "Output: $out\LocalTranslationAddin.dll"
