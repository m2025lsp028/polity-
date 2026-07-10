# Polity — An Explainer Video

A self-contained, animated **explainer video** about *polity* — built with plain
HTML, CSS, and JavaScript. It plays like a video right in your browser: animated
scenes on a timeline, play/pause controls, a scrubbable progress bar, synced
captions, and optional voice narration (via the browser's Web Speech API).

No build step, no frameworks, no dependencies.

## What it covers

The video walks through the core ideas of civics in eight short scenes:

1. **What is a polity?** — the hook
2. **Definition** — a society organised under one authority
3. **Forms of government** — democracy, monarchy, republic, oligarchy
4. **The three organs** — legislature, executive, judiciary
5. **Separation of powers** — checks and balances
6. **The rule of law** — everyone is equal before the law
7. **Citizen participation** — what keeps a polity alive
8. **Recap** — the big picture

## How to watch

**Option A — just open it**

Open `index.html` directly in any modern browser.

**Option B — serve it locally** (recommended, so narration/fonts load cleanly)

```bash
# Node (no install needed)
npx serve .

# or Python
python3 -m http.server 8000
```

Then visit the printed URL (e.g. `http://localhost:8000`).

**Option C — GitHub Pages**

Push this repo and enable **Settings → Pages → Deploy from branch** (root).
The video will be live at your Pages URL.

## Controls

| Action | Control |
| --- | --- |
| Play / Pause | ▶ button, or `Space` / `k` |
| Next / Previous scene | ⏭ / ⏮ buttons, or `→` / `←` |
| Scrub the timeline | Click the progress bar |
| Toggle narration | 🔊 button, or `m` |

> Narration uses the Web Speech API and is best-effort — it degrades gracefully
> in browsers or environments where speech synthesis isn't available. Captions
> always show regardless.

## Project structure

```
.
├── index.html   # scene markup + player shell
├── styles.css   # theme, layout, scene animations
├── script.js    # timeline engine, controls, captions, narration
└── README.md
```

## Customising

- **Edit content:** change the text inside each `<article class="scene">` in `index.html`.
- **Change timing/captions:** edit the `SCENES` array at the top of `script.js`.
- **Restyle:** tweak the CSS variables in `:root` and the `.bg-*` gradients in `styles.css`.

## Accessibility

- Captions are always visible and announced via `aria-live`.
- Full keyboard support for playback.
- Respects `prefers-reduced-motion`.


---

## 🎬 Hindi video (downloadable MP4)

In addition to the browser-based player, this repo includes a **ready-to-download
narrated video** about the Indian Constitution and its important Articles:

- **File:** [`polity_explainer_hindi.mp4`](polity_explainer_hindi.mp4)
- **Language:** Hindi, with clear female voice narration
- **Format:** 1920×1080 (Full HD), H.264 + AAC, ~3 minutes

### What the video covers (in Hindi)

- संविधान क्या है और यह कब लागू हुआ (what the Constitution is, when it came into force)
- अनुच्छेद, भाग और अनुसूचियों की संख्या (395 → ~448 articles, 22 → 25 parts, 8 → 12 schedules)
- मौलिक अधिकार — भाग 3, अनुच्छेद 12–35 (Fundamental Rights)
- महत्वपूर्ण अनुच्छेद: 14, 19, 21, 21A, 32, 44, 51A, 368, 370
- नीति-निदेशक तत्व और मौलिक कर्तव्य (DPSP & Fundamental Duties)
- सारांश (recap)

### How to get it

Download it from the repo (open the file on GitHub and click **Download**), or
clone the repo. You can then play it in any video player, or upload it to
YouTube / WhatsApp / a presentation.

### Regenerating / editing the video

The video is produced by a script that renders Hindi slides with Chromium and
generates narration with Google Text-to-Speech:

```bash
pip install gTTS imageio-ffmpeg playwright
python -m playwright install chromium
python video/generate_video.py
```

To change the content or narration, edit the `SCENES` list at the top of
[`video/generate_video.py`](video/generate_video.py) and re-run it.

> Narration uses gTTS (Google Text-to-Speech), which requires an internet
> connection when generating the audio. The generated `.mp4` needs no internet
> to play.
