"""Put a self-recorded voiceover under demo_silent.mp4, line by line in sync with the captions.

Usage (repo root, .venv active):  python video/sync_my_voice.py Voiceoverrecording.m4a
ONSETS = where each of the 8 lines starts in the recording (found with ffmpeg silencedetect).
"""
import json, subprocess, sys
from pathlib import Path
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "video" / "out"
FF = imageio_ffmpeg.get_ffmpeg_exe()
rec = Path(sys.argv[1])
ONSETS = [0.48, 10.10, 27.84, 45.15, 61.57, 77.06, 86.04, 96.46]
SPEECH_END = [9.41, 27.31, 44.46, 60.56, 76.58, 85.61, 95.72, 104.65]  # end of each line's speech

t = json.loads((OUT / "timings.json").read_text())
cap = [s - t["cut"] + 0.25 for s in t["starts"]]        # when each caption/scene starts in the video
total = t["total"]

parts, labels, prev_end = [], [], 0.0
for i in range(8):
    a, e = ONSETS[i] - 0.12, SPEECH_END[i] + 0.15
    length = e - a
    slot_end = cap[i + 1] - 0.3 if i < 7 else total - 0.3
    start = max(cap[i] - 0.12, prev_end + 0.2)
    tempo = min(1.12, max(1.0, length / (slot_end - start)))
    prev_end = start + length / tempo
    print(f"line {i+1}: caption {cap[i]:6.2f}s, voice {start+0.12:6.2f}-{prev_end:6.2f}s, speed x{tempo:.2f}")
    f = f"[0:a]atrim={a:.3f}:{e:.3f},asetpts=PTS-STARTPTS"
    if tempo > 1.001:
        f += f",atempo={tempo:.3f}"
    ms = int(start * 1000)
    f += f",adelay={ms}:all=1[s{i}]"
    parts.append(f); labels.append(f"[s{i}]")
fc = ";".join(parts) + ";" + "".join(labels) + \
     f"amix=inputs=8:normalize=0,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,apad,atrim=0:{total:.3f}[a]"
dst = OUT / "demo_myvoice.mp4"
subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(rec), "-i", str(OUT / "demo_silent.mp4"),
                "-filter_complex", fc, "-map", "1:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", f"{total:.3f}", str(dst)], check=True)
print("done:", dst)
