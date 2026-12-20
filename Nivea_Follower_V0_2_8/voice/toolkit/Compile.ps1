#requires -Version 7.0
# Run from an x64 Visual Studio Developer PowerShell with a Windows SDK.
$ErrorActionPreference = 'Stop'
$compiler = (Get-Command cl.exe -CommandType Application -ErrorAction Stop).Source
Push-Location -LiteralPath $PSScriptRoot
try {
    & $compiler /std:c++17 /EHsc /nologo /utf-8 /W3 /O2 encode.cpp /link ole32.lib mfplat.lib mfuuid.lib wmcodecdspuuid.lib xaudio2.lib
    if ($LASTEXITCODE -ne 0) { throw 'encode.cpp failed' }
    & $compiler /std:c++17 /EHsc /nologo /utf-8 /W3 /O2 xcheck.cpp /link ole32.lib xaudio2.lib
    if ($LASTEXITCODE -ne 0) { throw 'xcheck.cpp failed' }
} finally { Pop-Location }
