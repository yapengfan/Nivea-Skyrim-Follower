#Requires -Version 7.0
[CmdletBinding()]
param(
    [string] $Python = 'python',
    [string] $Compiler = (Join-Path $PSScriptRoot 'local\tools\Caprica.exe'),
    [string] $MO2,
    [switch] $VerifyMedia,
    [string] $FFmpeg = 'ffmpeg',
    [switch] $CheckBaseline,
    [switch] $OfflineNuget
)
$ErrorActionPreference='Stop'
$compilerPath = (Resolve-Path -LiteralPath $Compiler).Path
if ($MO2) { $MO2=(Resolve-Path -LiteralPath $MO2).Path }
if ($CheckBaseline -and !$MO2) { throw 'Specify -MO2 to check the unchanged 0.2.5 profile.' }
function Invoke-NiveaStep {
    param([string] $Program,[string[]] $Parameters)
    & $Program @Parameters
    if ($LASTEXITCODE -ne 0) { throw "$Program $Parameters failed ($LASTEXITCODE)" }
}
Push-Location $PSScriptRoot
try {
    $env:PYTHONUTF8='1'
    $env:PYTHONDONTWRITEBYTECODE='1'
    $env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
    Invoke-NiveaStep $Python @('-B','src/dialog.py')
    $compile=@('-B','src/compile.py','--compiler',$compilerPath)
    if ($MO2) {$compile+=@('--mo2',$MO2)}
    Invoke-NiveaStep $Python $compile
    Invoke-NiveaStep $Python @('-B','src/lab.py','--compiler',$compilerPath)
    Invoke-NiveaStep $Python @('-B','src/package_d1.py')
    Invoke-NiveaStep $Python @('-B','preview/build_preview.py','--require-gates')
    Invoke-NiveaStep $Python @('-B','qa/run.py')
    $restore=@('restore','qa/check/Check.csproj')
    if ($OfflineNuget) { $restore+=@('--source',"$HOME\.nuget\packages") }
    Invoke-NiveaStep 'dotnet' $restore
    Invoke-NiveaStep 'dotnet' @('build','qa/check/Check.csproj','--no-restore','-c','Release')
    $verify=@('-B','qa/audit.py')
    if ($CheckBaseline) {
        Invoke-NiveaStep $Python @('-B','tests/people.py','--profile',$MO2)
        $verify+=@('--mo2',$MO2)
    }
    Invoke-NiveaStep $Python $verify
    if ($VerifyMedia) {
        Invoke-NiveaStep $Python @('-B','qa/sound.py','--ffmpeg',$FFmpeg)
        Invoke-NiveaStep 'node' @('preview/check.cjs')
    }
    Invoke-NiveaStep $Python @('-B','src/delivery.py','--outputs')
} finally { Pop-Location }
