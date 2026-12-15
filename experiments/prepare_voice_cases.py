"""Create local WinRT Korean TTS fixtures. No external service."""

from pathlib import Path
import os
import csv
import subprocess
import sys

batch = "holdout" if "--holdout" in sys.argv else "fresh"
root = Path("local_data/long_eval", batch).resolve()
root.mkdir(parents=True, exist_ok=True)
lines = (
    Path(__file__)
    .with_name("voice_holdout.txt" if batch == "holdout" else "voice_cases.txt")
    .read_text("utf8")
    .splitlines()
)
with (root / "manifest.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "text"])
    for i, t in enumerate(lines, 1):
        p = root / f"{batch}{i}.wav"
        if p.exists() and p.with_suffix(".txt").read_text("utf8") != t:
            raise ValueError("Existing audio has another reference")
        p.with_suffix(".txt").write_text(t, "utf8")
        w.writerow([p.name, t])
script = r"""
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$synthType = [Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$streamType = [Windows.Media.SpeechSynthesis.SpeechSynthesisStream,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$voice = $synthType::AllVoices | Where-Object Language -eq 'ko-KR' | Select-Object -First 1
if (!$voice) { throw "Install a Korean Windows speech voice." }
$synth.Voice = $voice
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1'
} | Select-Object -First 1
foreach ($row in (Import-Csv -Encoding UTF8 $env:STT_MANIFEST)) {
    $path = Join-Path $env:STT_DEST $row.file
    if (Test-Path -LiteralPath $path) { continue }
    $operation = $synth.SynthesizeTextToStreamAsync($row.text)
    $speech = $asTask.MakeGenericMethod($streamType).Invoke($null, @($operation)).GetAwaiter().GetResult()
    $source = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($speech)
    $target = [IO.File]::Create($path + '.part')
    try { $source.CopyTo($target) }
    finally { $target.Dispose(); $source.Dispose(); $speech.Dispose() }
    [IO.File]::Move($path + '.part', $path)
}
$synth.Dispose()
"""
subprocess.run(
    ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
    check=True,
    env=dict(os.environ, STT_MANIFEST=str(root / "manifest.csv"), STT_DEST=str(root)),
)
