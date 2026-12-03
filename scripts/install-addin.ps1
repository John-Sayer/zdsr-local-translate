param(
    [string]$ZdsrDir = 'C:\Program Files (x86)\zdsr\zdsr',
    [string]$ServiceRoot = ''
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
if (-not $ServiceRoot) {
    $ServiceRoot = Join-Path $env:LOCALAPPDATA 'zdsr-local-translate'
}
New-Item -ItemType Directory -Force $ServiceRoot | Out-Null
$ServiceRoot = (Resolve-Path $ServiceRoot).Path

$sdk = Join-Path $ZdsrDir 'ZDSRTranslationAddin.dll'
if (-not (Test-Path $sdk)) {
    throw "ZDSRTranslationAddin.dll was not found in $ZdsrDir. Pass -ZdsrDir with your ZDSR installation directory."
}
if (-not (Test-Path (Join-Path $root 'service\server.py'))) {
    throw "service\server.py was not found in the repository."
}

$build = Join-Path $env:LOCALAPPDATA 'zdsr-local-translate-build'
$dll = Join-Path $build 'LocalTranslationAddin.dll'
if (-not (Test-Path $dll)) {
    & (Join-Path $PSScriptRoot 'build-addin.ps1') -ZdsrDir $ZdsrDir
}

if (Get-Process ZDSRMain, ZDSRMain_x64 -ErrorAction SilentlyContinue) {
    Write-Warning 'Please exit ZDSR before installing: the addin DLL is in use while ZDSR is running.'
    exit 1
}

# Install the runtime service outside the repository.
$svc = Join-Path $ServiceRoot 'service'
New-Item -ItemType Directory -Force $svc | Out-Null
foreach ($name in @('server.py', 'config.example.json', 'glossary.example.txt', 'requirements.txt')) {
    Copy-Item (Join-Path $root "service\$name") $svc -Force
}
$config = Join-Path $svc 'config.json'
if (-not (Test-Path $config)) {
    Copy-Item (Join-Path $root 'service\config.example.json') $config
    Write-Host "Created $config; edit it before first use."
}
Copy-Item (Join-Path $PSScriptRoot 'start-service.vbs') (Join-Path $ServiceRoot 'start.vbs') -Force

# Install the addin next to the ZDSR installation.
$dest = Join-Path $ZdsrDir 'addins\Translation\LocalTranslationAddin'
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item $dll $dest -Force
Set-Content -Path (Join-Path $dest 'service_root.txt') -Value $ServiceRoot -Encoding UTF8

Write-Host "Addin installed to $dest"
Write-Host "Service installed to $ServiceRoot"
Write-Host 'Start ZDSR, then choose "本地翻译" as the translation engine in its settings.'
