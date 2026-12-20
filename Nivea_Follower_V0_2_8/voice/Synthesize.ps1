#requires -Version 7.0
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.Speech
$source=Join-Path $PSScriptRoot '../data/handoff/Lines.tsv'
$lines=@(Import-Csv -LiteralPath $source -Encoding utf8 -Delimiter ([char]9))
if ($lines.Count -ne 100 -or ($lines.LineID | Sort-Object -Unique).Count -ne 100) { throw 'Expected 100 unique R01 rows.' }
$folder=Join-Path $PSScriptRoot 'master'
[void][IO.Directory]::CreateDirectory($folder)
$index=Join-Path $PSScriptRoot 'sources.tsv'
$cached=@{}
if (Test-Path -LiteralPath $index) {
    foreach ($r in (Import-Csv -LiteralPath $index -Delimiter ([char]9))) { $cached[$r.LineID]=$r }
}
$s=[System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $s.SelectVoice('Microsoft Zira Desktop')
    $v=$s.Voice
    if ($v.Id -ne 'TTS_MS_EN-US_ZIRA_11.0' -or $v.Culture.Name -ne 'en-US') { throw 'Wrong local voice' }
    $s.Volume=90
    $s.Rate=0
    $records=foreach ($row in $lines) {
        $id=$row.LineID
        if ($id -cnotmatch '^NV_R01_[A-Z0-9_]+$' -or [string]::IsNullOrWhiteSpace($row.VoiceEN)) { throw "Check line $id" }
        $path=Join-Path $folder "$id.wav"
        if (!$cached.ContainsKey($id) -or $cached[$id].VoiceEN -cne $row.VoiceEN -or
            $cached[$id].Token -ne $v.Id -or $cached[$id].Rate -ne $s.Rate -or $cached[$id].Volume -ne $s.Volume -or
            !(Test-Path -LiteralPath $path) -or $cached[$id].MasterSHA256 -ne (Get-FileHash -LiteralPath $path).Hash) {
            $s.SetOutputToWaveFile($path)
            $s.Speak($row.VoiceEN)
            $s.SetOutputToNull()
        }
        [pscustomobject]@{LineID=$id; VoiceEN=$row.VoiceEN; Token=$v.Id; Rate=$s.Rate; Volume=$s.Volume
            MasterSHA256=(Get-FileHash -LiteralPath $path).Hash}
    }
} finally { $s.Dispose() }
$records | Export-Csv -LiteralPath $index -Encoding utf8BOM -Delimiter ([char]9)
Write-Output "R01 local English masters verified: $($records.Count)"
