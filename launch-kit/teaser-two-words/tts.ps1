# Speaks each line of lines.json with the offline Windows voice "Heera" (English, India) into voice\<id>.wav
param([string]$Dir)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]
$null = [Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq "IAsyncOperation``1" })[0]
function Await($op, [Type]$type) { $t = $asTask.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; $t.Result }

$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -like "*Heera*" } | Select-Object -First 1
if (-not $voice) { throw "Heera voice not found" }
$synth.Voice = $voice
$lines = Get-Content -Raw -Encoding UTF8 (Join-Path $Dir "lines.json") | ConvertFrom-Json
New-Item -ItemType Directory -Force (Join-Path $Dir "voice") | Out-Null
foreach ($l in $lines) {
    $text = [System.Security.SecurityElement]::Escape($l.text)
    $ssml = "<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='en-IN'><voice name='$($voice.DisplayName)'><prosody rate='$($l.rate)' pitch='+0%'>$text</prosody></voice></speak>"
    $stream = Await ($synth.SynthesizeSsmlToStreamAsync($ssml)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
    $size = [uint32]$stream.Size
    $reader = New-Object Windows.Storage.Streams.DataReader($stream.GetInputStreamAt(0))
    $null = Await ($reader.LoadAsync($size)) ([uint32])
    $bytes = New-Object byte[] $size
    $reader.ReadBytes($bytes)
    [System.IO.File]::WriteAllBytes((Join-Path $Dir ("voice\" + $l.id + ".wav")), $bytes)
    "$($l.id) $size bytes"
}
