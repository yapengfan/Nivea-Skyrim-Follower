param([string]$Python='python',[string]$Compiler="$PSScriptRoot\local\tools\Caprica.exe",[string]$ReadOnlyMO2='', [switch]$SkipSource)
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
Push-Location -LiteralPath $PSScriptRoot
try {
function Invoke-NiveaPython {
    & $Python -B @args
    if($LASTEXITCODE){throw "Failed $args"}
}
$compilerPath=(Resolve-Path -LiteralPath $Compiler).Path
Invoke-NiveaPython data/qa/check_design.py
Invoke-NiveaPython src/native30.py
if($ReadOnlyMO2){
    Invoke-NiveaPython src/linker.py --compiler $compilerPath --mo2 $ReadOnlyMO2
    Invoke-NiveaPython src/site_refs30.py $ReadOnlyMO2
    Invoke-NiveaPython qa/nav30_sites.py $ReadOnlyMO2
    Invoke-NiveaPython qa/native30_audit.py $ReadOnlyMO2
} else {
    Invoke-NiveaPython qa/native30_audit.py
    Invoke-NiveaPython qa/nav30_sites.py
    Invoke-NiveaPython src/linker.py --compiler $compilerPath
}
Invoke-NiveaPython src/package30.py
Invoke-NiveaPython preview/build_q30.py
$env:DOTNET_CLI_TELEMETRY_OPTOUT=1
dotnet restore qa/check/Check.csproj --source "$HOME\.nuget\packages"
if($LASTEXITCODE){throw 'restore'}
dotnet build qa/check/Check.csproj --no-restore -c Release
if($LASTEXITCODE){throw 'build'}
$msg=dotnet qa/check/bin/Release/net8.0/Check.dll (Resolve-Path build\Data\NiveaFollower.esp).Path
$msg | Select-Object -Last 5
if($LASTEXITCODE){throw 'Mutagen readback'}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'qa\mutagen.txt'),($msg -join [char]10)+[char]10,[Text.UTF8Encoding]::new($false))
Invoke-NiveaPython qa/native30_negative.py
if($ReadOnlyMO2){
    Invoke-NiveaPython qa/run30.py $ReadOnlyMO2
} else {
    Invoke-NiveaPython qa/run30.py
}
if(!$SkipSource){ Invoke-NiveaPython src/delivery30.py }
} finally { Pop-Location }
