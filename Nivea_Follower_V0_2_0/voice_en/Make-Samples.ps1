#requires -Version 7.0
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.Speech
$english = Import-Csv -LiteralPath (Join-Path $PSScriptRoot '../localization/en.tsv') -Encoding utf8 -Delimiter ([char]9)
$chinese = Import-Csv -LiteralPath (Join-Path $PSScriptRoot '../../Nivea_Follower_V0_2_0_Design/NIVEA_V0.2.0_台词库.tsv') -Encoding utf8 -Delimiter ([char]9)
$ids = @('NV_GREETING_001', 'NV_FOLLOW_002', 'NV_COMBAT_001')
$extra = @('NV_TALK_002', 'NV_TALK_003', 'NV_TALK_008')
$lines = foreach ($id in ($ids + $extra)) {
    $en = @($english | Where-Object { $_.LineID -ceq $id })
    $zh = @($chinese | Where-Object { $_.LineID -ceq $id -and $_.试听 -eq '是' })
    if ($zh.Count -ne 1 -or $en.Count -ne 1) { throw "请核对试听台词 $id" }
    [pscustomobject]@{LineID=$id; EN=$en[0].Nivea_EN; ZH=$zh[0].妮薇娅台词}
}
$lines | Export-Csv -LiteralPath (Join-Path $PSScriptRoot 'lines.tsv') -Encoding utf8BOM -Delimiter ([char]9)
$previous = Join-Path $PSScriptRoot 'sources.tsv'
$existing = if (Test-Path -LiteralPath $previous) { Import-Csv -LiteralPath $previous -Encoding utf8 -Delimiter ([char]9) }
$metadata = foreach ($key in 'Natural', 'Reserved') {
    $speech = [System.Speech.Synthesis.SpeechSynthesizer]::new()
    try {
        $speech.SelectVoice('Microsoft Zira Desktop')
        $voice = $speech.Voice
        if ($voice.Id -ne 'TTS_MS_EN-US_ZIRA_11.0' -or $voice.Culture.Name -ne 'en-US') { throw '声线错误' }
        $speech.Volume = 90
        $folder = Join-Path $PSScriptRoot $key
        [void][IO.Directory]::CreateDirectory($folder)
        foreach ($row in $lines) {
            $id = $row.LineID
            if ($id -in $extra -and $key -eq 'Reserved') { continue }
            if ($row.EN -notmatch '^[A-Za-z,.!? ''-]+$' -or $row.EN -ne $row.EN.Trim()) { throw "核对英文试音文本 $id" }
            $rate = if ($id -eq 'NV_COMBAT_001') { 2 } else { 0 }
            if ($key -eq 'Reserved') { $rate -= 1 }
            $speech.Rate = $rate
            $path = Join-Path $folder "$id.wav"
            $cached = @($existing | Where-Object { $_ -and $_.LineID -ceq $id -and $_.Candidate -ceq $key -and $_.Text -ceq $row.EN -and $_.Token -eq $voice.Id -and $_.Rate -eq $rate -and $_.Volume -eq $speech.Volume })
            if ($cached.Count -ne 1 -or !(Test-Path -LiteralPath $path) -or (Get-FileHash -LiteralPath $path).Hash -ne $cached[0].SHA256) {
                $speech.SetOutputToWaveFile($path)
                $speech.Speak($row.EN)
                $speech.SetOutputToNull()
            }
            [pscustomobject]@{
                LineID=$id; Candidate=$key; Name=$voice.Name; Token=$voice.Id
                Culture=$voice.Culture.Name; Rate=$speech.Rate; Volume=$speech.Volume
                Text=$row.EN; Subtitle_ZH=$row.ZH; SHA256=(Get-FileHash -LiteralPath $path).Hash
            }
        }
    } finally { $speech.Dispose() }
}
$metadata | Export-Csv -LiteralPath (Join-Path $PSScriptRoot 'sources.tsv') -Encoding utf8BOM -Delimiter ([char]9)
$metadata | Format-Table LineID,Candidate,Name,Rate,Volume
