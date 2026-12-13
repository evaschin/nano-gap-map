param([string]$OutDir, [int]$Rate = 0)
Add-Type -AssemblyName System.Speech
$scenes = @(
 "Twenty years ago, nanoparticles in sunscreen, paint and sports socks were front-page news. The headlines moved on. The materials didn't.",
 "Searches for nanotechnology fell by 87 percent from 2004 to 2020. Over the same years, a published model from the Swiss lab Empa estimates that nano titanium dioxide entering Europe grew about twentyfold, to over a hundred thousand tonnes a year.",
 "This dashboard turns that model's raw data into one picture. Half of it goes down the drain. Sewage plants trap it in their sludge, and sludge is spread on fields. From 2000 to 2020, 48 percent of what reached the environment ended up in sludge-treated soil.",
 "So who measures it there? We checked 20 combinations of material and environment. We found routine monitoring for none of them, and no working detection method for seven. For carbon nanotubes in soil, according to a Danish model, the best detection limit is about ten million times above the predicted level.",
 "Who else works on this? Empa models the flows, but doesn't measure them. The EU Observatory for Nanomaterials, France's nano register, and analytical labs each cover a part. We found no public tool that puts the estimates next to the monitoring gap.",
 "For each material, the dashboard suggests where to measure first: sewage sludge for titanium dioxide, bathing lakes in summer for zinc oxide.",
 "Its limits: every number is a model estimate for Europe as a whole, ending in 2020, and our monitoring check was a one-hour search, not a systematic review.",
 "Try it at eva schin dot github dot io, slash nano gap map. After the headlines, someone still has to measure."
)
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
for ($i = 0; $i -lt $scenes.Count; $i++) {
  $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $s.SelectVoice("Microsoft Zira Desktop"); $s.Rate = $Rate
  $f = Join-Path $OutDir ("scene{0}.wav" -f ($i + 1))
  $s.SetOutputToWaveFile($f, $fmt); $s.Speak($scenes[$i]); $s.Dispose()
}
