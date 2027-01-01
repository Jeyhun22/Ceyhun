# East of Everywhere: production system

Makes narrated 3D Shorts for [@eastofeverywhere](https://www.youtube.com/@eastofeverywhere) with free tools. No paid service, no key and no password is stored here.

```
script.json ─ voice.py ─ sound.py ─ render.py ─ check.py ─ finished file ─ Windsor.ai ─ YouTube (private, scheduled)
 checked facts  voice,     music,      3D film     refuses                                       │
 EN + TR text   timings    effects                 bad files         data/views.csv ◄─ track.yml ┘
```

| Part | Tool | Licence |
|---|---|---|
| Voice | Kokoro (`kokoro-onnx`) | Apache-2.0 / MIT |
| Word timings, and a check that the voice said the right words | sherpa-onnx + NVIDIA Parakeet | Apache-2.0 / CC-BY-4.0 |
| 3D | three.js | MIT |
| Contact shadows | n8ao | CC0 |
| Glow and smooth edges | postprocessing | Zlib |
| Music and effects | made from scratch in `tools/soundlib.py` | ours |
| Fonts | Archivo Black, Inter | OFL |

## What runs by itself, and what does not

| Job | State |
|---|---|
| Voice, subtitles, sound, 3D, quality check | Automatic: one command per step, or the **Render an episode** workflow |
| Logging public views twice a day | Automatic: **Log public view counts** workflow |
| Upload and scheduling | Needs an outside service: Windsor.ai, free plan, 1 upload a day |
| Watch time and retention | Needs the owner's YouTube login (Windsor.ai or YouTube Studio) |
| Choosing topics, research, scripts, scenes | Done by Claude in a chat, not by this repository |
| Logo, banner, channel description | Owner only, in the YouTube app |
| Spending money, new accounts, legal or identity steps | Owner only |
| Endless uploads, paid AI video models, promised views or income | Not possible at $0 |

The official YouTube Data API is also free, but needs a Google Cloud project and the owner's own sign-in, and uploads from an unaudited project stay private. That is why Windsor.ai is used.

## Make an episode
1. Copy a folder in `episodes/`, write `script.json` from checked sources.
2. `npm ci && pip install -r requirements.txt`, then `python tools/voice.py episodes/NAME`
3. Write `scene.js` and `sound.py`, then test frames: `python tools/render.py episodes/NAME sheet 1 5 10`
4. `python episodes/NAME/sound.py && python tools/render.py episodes/NAME && python tools/check.py episodes/NAME/build/NAME.mp4`
5. Add it to `publish/queue.json`.

Or, from a phone: **Actions → Render an episode → Run workflow**. The video is then under *Artifacts* on that run's page for 30 days.

See `research/viewer-needs.md` for the format rules and `research/ideas.md` for the next stories.
