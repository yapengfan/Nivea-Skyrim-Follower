#requires -Version 7.0
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.Speech
$source = Join-Path $PSScriptRoot '../../Nivea_Follower_V0_2_0_Design/NIVEA_V0.2.0_台词库.tsv'
if ((Get-FileHash -LiteralPath $source).Hash -ne 'E3B349B2840D0002BB307B885F7245B112C7E7E3DF133B462694BAD108D4C776') {
    throw '台词本已变化，请重新核对试听授权行。'
}
$lines = Import-Csv -LiteralPath $source -Encoding utf8 -Delimiter ([char]9)
$rates = [ordered]@{NV_GREETING_001=0; NV_FOLLOW_002=0; NV_COMBAT_001=2}
$voices = [ordered]@{Huihui='Microsoft Huihui Desktop'; Yaoyao='Microsoft Yaoyao'}
$metadata = foreach ($key in $voices.Keys) {
    $speech = [System.Speech.Synthesis.SpeechSynthesizer]::new()
    try {
        $speech.SelectVoice($voices[$key])
        $voice = $speech.Voice
        if ($voice.Name -ne $voices[$key] -or $voice.Culture.Name -ne 'zh-CN') { throw '声线错误' }
        $speech.Volume = 90
        $folder = Join-Path $PSScriptRoot $key
        [void][IO.Directory]::CreateDirectory($folder)
        foreach ($id in $rates.Keys) {
            $row = @($lines | Where-Object { $_.LineID -eq $id -and $_.试听 -eq '是' })
            if ($row.Count -ne 1) { throw "无法核对试听行 $id" }
            $speech.Rate = $rates[$id]
            $path = Join-Path $folder "$id.wav"
            $speech.SetOutputToWaveFile($path)
            $speech.Speak($row[0].妮薇娅台词)
            $speech.SetOutputToNull()
            [pscustomobject]@{
                LineID=$id; Candidate=$key; Name=$voice.Name; Token=$voice.Id
                Culture=$voice.Culture.Name; Rate=$speech.Rate; Volume=$speech.Volume
                Text=$row[0].妮薇娅台词; SHA256=(Get-FileHash -LiteralPath $path).Hash
            }
        }
    } finally { $speech.Dispose() }
}
$metadata | Export-Csv -LiteralPath (Join-Path $PSScriptRoot 'sources.tsv') -Encoding utf8BOM -Delimiter ([char]9)
$metadata | Format-Table LineID,Candidate,Name,Rate,Volume
