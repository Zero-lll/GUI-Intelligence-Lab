$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$secret = Read-Host "Anthropic Console API key (hidden, this process only)" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
try {
    $key = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
    if ($key -notmatch '^sk-ant-[a-zA-Z0-9_-]{20,}$') { throw "Expected an Anthropic API key" }
    $env:ANTHROPIC_API_KEY = $key
    Remove-Item Env:LAB_ALLOW -ErrorAction SilentlyContinue
    Remove-Item Env:LAB_CATALOG -ErrorAction SilentlyContinue
    Write-Output "Credential supplied for this launch only. Cloud execution remains locked. Stop existing Lab before launch."
    & .\start.cmd
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
    $secret.Dispose()
    $key = $null
    Remove-Item Env:ANTHROPIC_API_KEY -ErrorAction SilentlyContinue
}
