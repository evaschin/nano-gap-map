# Demo video script (final)

Total length: 1:46.9. Voice: Windows text-to-speech (Microsoft Zira), rate +1. Times are where each line starts in `video/out/demo.mp4`; `demo_silent.mp4` has the same picture without voice, so you can record your own voice over it with these times.

| # | Starts | Length | Screen | Narration |
|---|---|---|---|---|
| 1 | 0:00.5 | 9.5 s | Tab 1 header (kicker "After the headlines"), scroll to "What made the headlines" / "What happened after" | Twenty years ago, nanoparticles in sunscreen, paint and sports socks were front-page news. The headlines moved on. The materials didn't. |
| 2 | 0:10.6 | 15.4 s | Tab 2: chart of searches vs. tonnes; hover 2004 and 2020 search points, then the black TiO₂ line | Searches for nanotechnology fell by 87% from 2004 to 2020. Over the same years, a published model from the Swiss lab Empa estimates that nano-TiO₂ entering Europe grew about twentyfold, to over 100,000 tonnes a year. |
| 3 | 0:26.6 | 16.5 s | Tab 3: metric cards, Sankey; hover "Down the drain" and "Sludge-treated soil 21,965 t"; takeaway | This dashboard turns that model's raw data into one picture. Half of it goes down the drain. Sewage plants trap it in their sludge, and sludge is spread on fields. From 2000 to 2020, 48% of what reached the environment ended up in sludge-treated soil. |
| 4 | 0:43.7 | 17.8 s | Tab 4: metric cards, status grid with a red chip's tooltip; open "Detection limit vs. predicted concentration" | So who measures it there? We checked 20 combinations of material and environment. We found routine monitoring for none of them, and no working detection method for 7. For carbon nanotubes in soil, according to a Danish model, the best detection limit is about 10 million times above the predicted level. |
| 5 | 1:02.1 | 16.0 s | Tab 1: "Who else works on this" and "What's missing" cards | Who else works on this? Empa models the flows, but doesn't measure them. The EU Observatory for Nanomaterials, France's nano register, and analytical labs each cover a part. We found no public tool that puts the estimates next to the monitoring gap. |
| 6 | 1:18.7 | 8.7 s | Tab 5: card 1 for TiO₂ (sewage sludge), then click ZnO (bathing waters) | For each material, the dashboard suggests where to measure first: sewage sludge for TiO₂, bathing lakes in summer for zinc oxide. |
| 7 | 1:27.9 | 9.4 s | Tab 1 (TiO₂ selected again): "What this dashboard can't do (yet)" card | Its limits: every number is a model estimate for Europe as a whole, ending in 2020, and our monitoring check was a one-hour search, not a systematic review. |
| 8 | 1:37.9 | 7.8 s | Top of the page with the URL banner | Try it at evaschin.github.io/nano-gap-map. After the headlines, someone still has to measure. |

Rebuild: activate `.venv`, then `python video/make_video.py` (needs `pip install playwright imageio-ffmpeg`, `python -m playwright install ffmpeg`, and Microsoft Edge). Voice: `powershell -NoProfile -ExecutionPolicy Bypass -File video\make_voiceover.ps1 -OutDir video\narration -Rate 1`.
