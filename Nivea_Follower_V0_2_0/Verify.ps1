[CmdletBinding()]
param(
    [switch]$Rebuild,
    [switch]$PackagesOnly,
    [string]$Python = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
)
$ErrorActionPreference='Stop'
$oldUTF8=$env:PYTHONUTF8
$env:PYTHONUTF8='1'
function Invoke-NiveaPython {
    param([Parameter(ValueFromRemainingArguments)] [string[]] $Arguments)
    & $Python -B @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Verification failed in $($Arguments[0])" }
}
Push-Location -LiteralPath $PSScriptRoot
try {
    if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw "Python runtime missing: $Python" }
    if ($PackagesOnly) {
        if ($Rebuild) { throw 'Choose either -PackagesOnly or -Rebuild.' }
        Write-Output 'Checking sealed archives against the saved verification reports. No live game or build tools required.'
        Invoke-NiveaPython 'src/accept.py'
        return
    }
    if ($Rebuild) {
        Invoke-NiveaPython 'papyrus/build.py'
        Invoke-NiveaPython 'src/build.py'
    }
    if (!(Test-Path -LiteralPath 'build/Data/NiveaFollower.esp')) {
        throw 'No local build. Use -PackagesOnly for downloaded archives, or -Rebuild to build from source.'
    }
    Invoke-NiveaPython 'papyrus/verify.py' '--local'
    $result = & dotnet run --project check
    if ($LASTEXITCODE -ne 0 -or !($result -match '^PASS ')) { throw 'Mutagen verification failed' }
    $result | Set-Content -LiteralPath 'reports/mutagen.txt' -Encoding utf8
    $result | Select-Object -Last 1
    if ($Rebuild) {
        Invoke-NiveaPython 'src/package.py'
    } else {
        Invoke-NiveaPython 'src/validate.py'
    }
    Invoke-NiveaPython 'src/accept.py'
    Invoke-NiveaPython 'audit/check.py' '--assets-only' '--package' 'dist/NiveaFollower_SE_0.2.0_TEST_EN_ZH_Full.zip'
} finally {
    Pop-Location
    $env:PYTHONUTF8=$oldUTF8
}
