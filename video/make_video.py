"""Record the demo video of the dashboard and add the voiceover.

Run from the repo root with the .venv active:
    python video/make_video.py
Needs: pip install playwright imageio-ffmpeg, and Microsoft Edge installed.
Output: video/out/demo.mp4 (with voice), demo_silent.mp4, demo.srt, frames/*.png
"""
import json, subprocess, time, wave, array
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
VID = ROOT / "video"
OUT = VID / "out"; OUT.mkdir(exist_ok=True)
NAR = VID / "narration"
URL = (ROOT / "dashboard" / "index.html").as_uri() + "#problem"
FF = imageio_ffmpeg.get_ffmpeg_exe()
PAUSE = 0.6   # silence between scenes (s)

CAPTIONS = [
    "Twenty years ago, nanoparticles in sunscreen, paint and sports socks were front-page news. The headlines moved on. The materials didn't.",
    "Searches for nanotechnology fell by 87% from 2004 to 2020. Over the same years, a published model from the Swiss lab Empa estimates that nano-TiO₂ entering Europe grew about twentyfold, to over 100,000 tonnes a year.",
    "This dashboard turns that model's raw data into one picture. Half of it goes down the drain. Sewage plants trap it in their sludge, and sludge is spread on fields. From 2000 to 2020, 48% of what reached the environment ended up in sludge-treated soil.",
    "So who measures it there? We checked 20 combinations of material and environment. We found routine monitoring for none of them, and no working detection method for 7. For carbon nanotubes in soil, according to a Danish model, the best detection limit is about 10 million times above the predicted level.",
    "Who else works on this? Empa models the flows, but doesn't measure them. The EU Observatory for Nanomaterials, France's nano register, and analytical labs each cover a part. We found no public tool that puts the estimates next to the monitoring gap.",
    "For each material, the dashboard suggests where to measure first: sewage sludge for TiO₂, bathing lakes in summer for zinc oxide.",
    "Its limits: every number is a model estimate for Europe as a whole, ending in 2020, and our monitoring check was a one-hour search, not a systematic review.",
    "Try it at evaschin.github.io/nano-gap-map. After the headlines, someone still has to measure.",
]


def wav_len(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


DUR = [wav_len(NAR / f"scene{i}.wav") for i in range(1, 9)]

# Fake cursor + caption bar + banner, injected into the page (Playwright videos show no mouse).
INIT_JS = r"""
window.addEventListener('DOMContentLoaded', () => {
  const st = document.createElement('style');
  st.textContent = `
   #fakeCursor{position:fixed;left:0;top:0;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;
     background:rgba(230,40,40,.85);border:2px solid #fff;box-shadow:0 0 4px rgba(0,0,0,.6);z-index:2147483647;pointer-events:none;transition:transform .12s}
   #fakeCursor.down{transform:scale(1.8);background:rgba(230,40,40,.4)}
   #capBar{position:fixed;left:50%;bottom:10px;transform:translateX(-50%);max-width:1180px;width:max-content;
     background:rgba(15,15,20,.82);color:#fff;font:600 17px/1.35 system-ui,Segoe UI,sans-serif;padding:7px 14px;border-radius:6px;
     z-index:2147483646;pointer-events:none;text-align:center}
   #capBar:empty{display:none}
   #urlBanner{position:fixed;left:50%;top:46%;transform:translate(-50%,-50%);background:#fff;color:#111;border:3px solid #111;
     font:700 30px/1.4 system-ui,Segoe UI,sans-serif;padding:18px 30px;border-radius:10px;z-index:2147483645;text-align:center;
     box-shadow:0 8px 30px rgba(0,0,0,.4);display:none;white-space:nowrap}
   #urlBanner small{display:block;font-weight:500;font-size:19px;color:#444}
   #fakeTip{position:fixed;background:#333;color:#fff;font:13px/1.35 system-ui,sans-serif;padding:6px 9px;border-radius:4px;
     max-width:340px;z-index:2147483640;pointer-events:none;display:none}`;
  document.head.appendChild(st);
  for (const id of ['fakeCursor','capBar','urlBanner','fakeTip']) { const d=document.createElement('div'); d.id=id; document.body.appendChild(d); }
  const c = document.getElementById('fakeCursor');
  document.addEventListener('mousemove', e => { c.style.left=e.clientX+'px'; c.style.top=e.clientY+'px'; }, true);
  document.addEventListener('mousedown', () => c.classList.add('down'), true);
  document.addEventListener('mouseup', () => setTimeout(()=>c.classList.remove('down'),150), true);
});
"""


class Rec:
    def __init__(self, page):
        self.p = page
        self.mx, self.my = 640, 360

    def move(self, x, y, steps=30):
        self.p.mouse.move(x, y, steps=steps); self.mx, self.my = x, y

    def wait(self, s):
        self.p.wait_for_timeout(int(s * 1000))

    def box(self, sel):
        return self.p.locator(sel).first.bounding_box()

    def move_to(self, sel, dx=0.5, dy=0.5, steps=30):
        b = self.box(sel)
        self.move(b["x"] + b["width"] * dx, b["y"] + b["height"] * dy, steps)

    def click(self, sel):
        self.move_to(sel)
        self.wait(0.15)
        self.p.mouse.down(); self.wait(0.08); self.p.mouse.up()
        self.wait(0.3)

    def tab(self, name):
        self.click(f'#tabs a[data-tab="{name}"]')

    def scroll(self, sel, where="top", extra=12, wait=1.2):
        self.p.evaluate("""([sel, where, extra]) => {
          const el = document.querySelector(sel), r = el.getBoundingClientRect();
          const barH = document.querySelector('.bar').getBoundingClientRect().height;
          let y = r.top + scrollY - barH - extra;
          if (where === 'center') { const avail = innerHeight - barH - 70; y = r.top + scrollY - barH - Math.max(10, (avail - r.height) / 2); }
          if (where === 'page-top') y = 0;
          window.scrollTo({top: Math.max(0, y), behavior: 'smooth'});
        }""", [sel, where, extra])
        self.wait(wait)

    def caption(self, text):
        self.p.evaluate("t => document.getElementById('capBar').textContent = t", text)

    def plot_point(self, div, trace_test, xval):
        """Screen position of a Plotly data point (trace chosen by JS test on the trace)."""
        return self.p.evaluate("""([div, test, xval]) => {
          const gd = document.getElementById(div), fl = gd._fullLayout;
          const tr = gd._fullData.find(t => eval(test));
          const i = tr.x.indexOf(xval);
          const xa = fl[tr.xaxis.replace('x','xaxis')], ya = fl[tr.yaxis.replace('y','yaxis')];
          const r = gd.getBoundingClientRect();
          return [r.left + xa._offset + xa.d2p(tr.x[i]), r.top + ya._offset + ya.d2p(tr.y[i])];
        }""", [div, trace_test, xval])

    def sankey_node(self, label):
        return self.p.evaluate("""label => {
          const g = [...document.querySelectorAll('#ch-sankey .sankey-node')].find(n => n.textContent.includes(label));
          const r = g.querySelector('.node-rect').getBoundingClientRect();
          return [r.left + r.width/2, r.top + Math.min(r.height/2, 40)];
        }""", label)


def scene1(r):
    r.move(900, 300, 10); r.wait(3.2)
    r.scroll("#sec-problem .cols2", extra=14, wait=1.6)
    r.move_to("#sec-problem .cols2 .card:nth-child(1)", 0.5, 0.35, 40); r.wait(1.3)
    r.move_to("#sec-problem .cols2 .card:nth-child(2)", 0.5, 0.35, 40)


def scene2(r):
    r.tab("attention")
    r.p.wait_for_selector("#ch-headlines .main-svg")
    r.scroll("#ch-headlines", extra=6, wait=1.3)
    x, y = r.plot_point("ch-headlines", "t.yaxis==='y'", 2004); r.move(x, y, 35); r.wait(3.0)
    x, y = r.plot_point("ch-headlines", "t.yaxis==='y'", 2020); r.move(x, y, 45); r.wait(3.0)
    x, y = r.plot_point("ch-headlines", "t.yaxis==='y2' && t.line.width===3", 2016); r.move(x, y, 35); r.wait(1.2)
    x, y = r.plot_point("ch-headlines", "t.yaxis==='y2' && t.line.width===3", 2020); r.move(x, y, 30)


def scene3(r):
    r.tab("end-up")
    r.p.wait_for_selector("#ch-sankey .main-svg")
    r.wait(2.0)
    r.scroll("#ch-sankey", extra=4, wait=1.3)
    x, y = r.sankey_node("Down the drain"); r.move(x, y, 35); r.wait(3.2)
    x, y = r.sankey_node("Sludge-treated soil"); r.move(x, y, 40); r.wait(3.6)
    r.p.mouse.move(1260, 700, steps=10)  # off the chart to drop the hover label
    r.scroll("#t2", where="center", wait=1.3)
    r.move_to("#t2", 0.3, 0.5, 30)


def scene4(r):
    r.tab("measure")
    r.p.wait_for_selector("#statusGrid .chip")
    r.move(400, 330, 25)
    r.wait(2.0)
    r.scroll("#statusGrid", where="center", wait=1.3)
    chip = "#statusGrid .chip.no_method"
    r.move_to(chip, 0.5, 0.5, 35)
    r.p.evaluate("""sel => { const c = document.querySelector(sel), b = c.getBoundingClientRect(), t = document.getElementById('fakeTip');
       t.textContent = c.title; t.style.display='block'; t.style.left = (b.left + 10) + 'px'; t.style.top = (b.bottom + 8) + 'px'; }""", chip)
    r.wait(3.2)
    r.p.evaluate("document.getElementById('fakeTip').style.display='none'")
    det = "#sec-measure details:has(#ch-detect) > summary"
    r.scroll(det, where="center", wait=1.1)
    r.click(det)
    r.p.wait_for_selector("#ch-detect .main-svg")
    r.scroll("#ch-detect", extra=6, wait=1.3)
    r.move_to("#ch-detect", 0.45, 0.25, 30)


def scene5(r):
    r.tab("problem")
    r.scroll("#sec-problem .cols3", extra=14, wait=1.5)
    r.move_to("#sec-problem .cols3 > :nth-child(1)", 0.5, 0.3, 35); r.wait(2.0)
    r.move_to("#sec-problem .cols3 > :nth-child(1)", 0.5, 0.7, 30); r.wait(2.5)
    r.move_to("#sec-problem .cols3 > :nth-child(2)", 0.5, 0.3, 35); r.wait(2.5)
    r.move_to("#sec-problem .cols3 > :nth-child(2)", 0.5, 0.7, 30)


def scene6(r):
    r.tab("help")
    r.scroll("#help1", where="center", wait=1.2)
    r.move_to("#help1", 0.3, 0.5, 25); r.wait(2.2)
    r.click('#matSeg button[data-m="ZnO"]')
    r.wait(0.4)
    r.move_to("#help1", 0.3, 0.5, 30)


def scene7(r):
    r.click('#matSeg button[data-m="TiO2"]')
    r.tab("problem")
    r.scroll("#sec-problem .cols3", extra=14, wait=1.4)
    r.move_to("#sec-problem .cols3 > :nth-child(3)", 0.5, 0.3, 35); r.wait(2.0)
    r.move_to("#sec-problem .cols3 > :nth-child(3)", 0.5, 0.7, 30)


def scene8(r):
    r.scroll("body", where="page-top", wait=1.3)
    r.p.evaluate("""() => { const b = document.getElementById('urlBanner');
       b.innerHTML = 'evaschin.github.io/nano-gap-map/dashboard<small>Code: github.com/evaschin/nano-gap-map</small>'; b.style.display='block'; }""")
    r.move(640, 520, 20)


SCENES = [scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8]


def record():
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel="msedge", headless=True)
        ctx = br.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(OUT / "raw"),
                             record_video_size={"width": 1280, "height": 720})
        ctx.add_init_script(INIT_JS)
        page = ctx.new_page()
        t0 = time.monotonic()
        page.goto(URL)
        page.wait_for_selector("#matSeg button", state="attached")
        page.wait_for_timeout(1500)
        r = Rec(page)
        starts = []
        for i, fn in enumerate(SCENES):
            s = time.monotonic() - t0
            starts.append(s)
            r.caption(CAPTIONS[i])
            fn(r)
            used = time.monotonic() - t0 - s
            slot = DUR[i] + PAUSE
            print(f"scene {i+1}: actions {used:.1f}s, voice {DUR[i]:.1f}s")
            if used < slot:
                page.wait_for_timeout(int((slot - used) * 1000))
        end = time.monotonic() - t0 + 0.8
        page.wait_for_timeout(800)
        raw = page.video.path()
        ctx.close(); br.close()
    return Path(raw), starts, end


def build_audio(starts, cut, total, path):
    with wave.open(str(NAR / "scene1.wav")) as w:
        rate, sw, ch = w.getframerate(), w.getsampwidth(), w.getnchannels()
    assert sw == 2 and ch == 1
    buf = array.array("h", [0]) * int(total * rate + rate)
    for i, s in enumerate(starts):
        with wave.open(str(NAR / f"scene{i+1}.wav")) as w:
            a = array.array("h", w.readframes(w.getnframes()))
        o = int((s - cut + 0.25) * rate)
        buf[o:o + len(a)] = a
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(buf[: int(total * rate)].tobytes())


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    raw, starts, end = record()
    cut = max(0, starts[0] - 0.2)
    total = end - cut
    print("raw video:", raw, "cut at", round(cut, 2), "total", round(total, 1), "s")
    (OUT / "timings.json").write_text(json.dumps({"starts": starts, "cut": cut, "total": total, "dur": DUR}))
    voice = OUT / "voice_track.wav"
    build_audio(starts, cut, total, voice)
    venc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-r", "25"]
    subprocess.run([FF, "-y", "-ss", f"{cut:.3f}", "-i", str(raw), "-t", f"{total:.3f}", *venc, "-an",
                    str(OUT / "demo_silent.mp4")], check=True)
    subprocess.run([FF, "-y", "-i", str(OUT / "demo_silent.mp4"), "-i", str(voice), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(OUT / "demo.mp4")], check=True)
    with open(OUT / "demo.srt", "w", encoding="utf-8") as f:
        for i, s in enumerate(starts):
            a = s - cut + 0.25
            f.write(f"{i+1}\n{srt_time(a)} --> {srt_time(a + DUR[i])}\n{CAPTIONS[i]}\n\n")
    fr = OUT / "frames"; fr.mkdir(exist_ok=True)
    for i, s in enumerate(starts):
        t = s - cut + DUR[i] * 0.8
        subprocess.run([FF, "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(OUT / "demo.mp4"),
                        "-frames:v", "1", str(fr / f"scene{i+1}.png")], check=True)
    print("done:", OUT / "demo.mp4")


if __name__ == "__main__":
    main()
