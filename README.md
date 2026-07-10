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
