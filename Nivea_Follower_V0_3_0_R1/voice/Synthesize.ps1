#requires -Version 7.0
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.Speech
$source=Join-Path $PSScriptRoot '../data/handoff/quest.json'
$lines=@((Get-Content -Raw -LiteralPath $source -Encoding utf8 | ConvertFrom-Json).voices)
if ($lines.Count -ne 125 -or ($lines.LineID | Sort-Object -Unique).Count -ne 125) { throw 'Expected 125 unique Q30 rows.' }
if (@($lines | Where-Object { $_.Speaker -cne '妮薇娅' }).Count) {throw 'Unexpected speaker'}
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
        if ($id -cnotmatch '^NV_PQ_[A-Z0-9_]+$' -or [string]::IsNullOrWhiteSpace($row.VoiceEN)) { throw "Check line $id" }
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
Write-Output "Q30 local English masters verified: $($records.Count)"
