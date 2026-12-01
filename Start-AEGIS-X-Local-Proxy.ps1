$ErrorActionPreference = "Stop"

$Node = "G:\apps\nodes.js\node.exe"
$Proxy = "G:\project 1\AEGIS-X\frontend\scripts\local-proxy.mjs"

$CertDir = Join-Path $env:LOCALAPPDATA "AEGIS-X\certs"
$Cert = Join-Path $CertDir "aegisx-local.pem"
$Key = Join-Path $CertDir "aegisx-local-key.pem"

if (-not (Test-Path $Node)) {
    $Node = (Get-Command node.exe -ErrorAction Stop).Source
}

if (-not (Test-Path $Proxy)) {
    throw "Proxy script not found: $Proxy"
}

if (-not (Test-Path $Cert) -or -not (Test-Path $Key)) {
    throw "HTTPS certificate or private key is missing: $CertDir"
}

Write-Host "Starting AEGIS X Local HTTPS Proxy..." -ForegroundColor Cyan
Write-Host "Frontend: https://aegisx.test"
Write-Host "Backend:  https://api.aegisx.test/docs"

& $Node $Proxy
