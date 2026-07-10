/*
 * Polity — Explainer Video engine
 * A tiny, dependency-free "video" player that steps through animated
 * scenes on a timeline, syncs captions, and optionally narrates with
 * the browser's Web Speech API.
 */
(function () {
  "use strict";

  // Each scene: how long it stays on screen (seconds) + its caption/narration.
  const SCENES = [
    {
      duration: 6,
      caption: "What is a polity? Let's break it down.",
    },
    {
      duration: 10,
      caption:
        "A polity is any group of people organised under a single government or authority — from a city to a whole nation.",
    },
    {
      duration: 11,
      caption:
        "Polities differ by where power sits: democracy, monarchy, republic, or oligarchy.",
    },
    {
      duration: 10,
      caption:
        "Government work is split into three organs: the legislature makes laws, the executive implements them, and the judiciary interprets them.",
    },
    {
      duration: 9,
      caption:
        "Separation of powers keeps each branch in check, so no single organ can seize total control.",
    },
    {
      duration: 8,
      caption:
        "Under the rule of law, everyone — including those who govern — is equal before the law.",
    },
    {
      duration: 10,
      caption:
        "A polity stays alive through active citizens who vote, speak up, respect others' rights, and participate.",
    },
    {
      duration: 8,
      caption:
        "In short: a polity is people, organised — powered by its citizens. Thanks for watching!",
    },
  ];

  const TICK = 100; // ms between timeline updates

  // ----- Elements -----
  const body = document.body;
  const scenes = Array.from(document.querySelectorAll(".scene"));
  const captionEl = document.getElementById("caption");
  const playBtn = document.getElementById("playBtn");
  const prevBtn = document.getElementById("prevBtn");
  const nextBtn = document.getElementById("nextBtn");
  const muteBtn = document.getElementById("muteBtn");
  const progress = document.getElementById("progress");
  const progressFill = document.getElementById("progressFill");
  const markers = document.getElementById("markers");
  const timeEl = document.getElementById("time");

  // ----- Derived timeline -----
  const total = SCENES.reduce((s, sc) => s + sc.duration, 0);
  const starts = [];
  SCENES.reduce((acc, sc, i) => {
    starts[i] = acc;
    return acc + sc.duration;
  }, 0);

  // ----- State -----
  let elapsed = 0; // seconds
  let current = -1;
  let playing = false;
  let muted = false;
  let timer = null;

  // ----- Narration (best-effort; degrades gracefully) -----
  const synth = window.speechSynthesis || null;
  function speak(text) {
    if (!synth || muted) return;
    try {
      synth.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.rate = 1;
      u.pitch = 1;
      u.lang = "en-US";
      synth.speak(u);
    } catch (e) {
      /* narration is optional */
    }
  }
  function stopSpeaking() {
    if (synth) {
      try { synth.cancel(); } catch (e) {}
    }
  }

  // ----- Rendering -----
  function sceneIndexFor(t) {
    for (let i = SCENES.length - 1; i >= 0; i--) {
      if (t >= starts[i]) return i;
    }
    return 0;
  }

  function showScene(i, { narrate = true } = {}) {
    if (i === current) return;
    current = i;
    scenes.forEach((el, idx) => el.classList.toggle("active", idx === i));
    captionEl.textContent = SCENES[i].caption;
    if (narrate) speak(SCENES[i].caption);
  }

  function fmt(sec) {
    const s = Math.max(0, Math.floor(sec));
    const m = Math.floor(s / 60);
    const r = s % 60;
    return m + ":" + String(r).padStart(2, "0");
  }

  function render() {
    const idx = sceneIndexFor(elapsed);
    const wasSame = idx === current;
    showScene(idx, { narrate: !wasSame && playing });
    const pct = Math.min(100, (elapsed / total) * 100);
    progressFill.style.width = pct + "%";
    progress.setAttribute("aria-valuenow", Math.round(pct));
    timeEl.textContent = fmt(elapsed) + " / " + fmt(total);
  }

  // ----- Playback loop -----
  function tick() {
    elapsed += TICK / 1000;
    if (elapsed >= total) {
      elapsed = total;
      render();
      pause();
      return;
    }
    render();
  }

  function play() {
    if (playing) return;
    if (elapsed >= total) elapsed = 0; // replay from start
    playing = true;
    body.classList.add("playing");
    // narrate the current scene on (re)start
    speak(SCENES[sceneIndexFor(elapsed)].caption);
    timer = setInterval(tick, TICK);
  }

  function pause() {
    playing = false;
    body.classList.remove("playing");
    stopSpeaking();
    if (timer) { clearInterval(timer); timer = null; }
  }

  function toggle() {
    playing ? pause() : play();
  }

  function seekToScene(i) {
    i = Math.max(0, Math.min(SCENES.length - 1, i));
    elapsed = starts[i];
    stopSpeaking();
    current = -1; // force refresh + narration
    render();
  }

  function seekToPct(pct) {
    elapsed = Math.max(0, Math.min(1, pct)) * total;
    stopSpeaking();
    current = -1;
    render();
  }

  // ----- Build progress markers per scene -----
  starts.forEach((s, i) => {
    if (i === 0) return;
    const m = document.createElement("div");
    m.className = "marker";
    m.style.left = (s / total) * 100 + "%";
    markers.appendChild(m);
  });

  // ----- Events -----
  playBtn.addEventListener("click", toggle);
  nextBtn.addEventListener("click", () => seekToScene(sceneIndexFor(elapsed) + 1));
  prevBtn.addEventListener("click", () => {
    // if we're more than 1.5s into a scene, restart it; else go back one
    const i = sceneIndexFor(elapsed);
    if (elapsed - starts[i] > 1.5) seekToScene(i);
    else seekToScene(i - 1);
  });

  muteBtn.addEventListener("click", () => {
    muted = !muted;
    body.classList.toggle("muted", muted);
    if (muted) stopSpeaking();
    else if (playing) speak(SCENES[current].caption);
  });

  progress.addEventListener("click", (e) => {
    const rect = progress.getBoundingClientRect();
    seekToPct((e.clientX - rect.left) / rect.width);
  });

  progress.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") { seekToPct((elapsed + 5) / total); e.preventDefault(); }
    if (e.key === "ArrowLeft") { seekToPct((elapsed - 5) / total); e.preventDefault(); }
  });

  // Keyboard shortcuts on the whole document
  document.addEventListener("keydown", (e) => {
    if (e.target.closest("input, textarea")) return;
    if (e.code === "Space" || e.key === "k") { toggle(); e.preventDefault(); }
    if (e.key === "ArrowRight") seekToScene(sceneIndexFor(elapsed) + 1);
    if (e.key === "ArrowLeft") seekToScene(sceneIndexFor(elapsed) - 1);
    if (e.key === "m") muteBtn.click();
  });

  // Pause when the tab is hidden (stops runaway narration)
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && playing) pause();
  });

  // Some browsers keep speech queued on unload — clear it.
  window.addEventListener("beforeunload", stopSpeaking);

  // ----- Init -----
  seekToScene(0);
})();
